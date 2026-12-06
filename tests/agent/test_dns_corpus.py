"""Verify the 200+ domain category table and safe 50/20 DNS test corpus (R-F2-03/04/09)."""
import csv
from pathlib import Path

from dnslib import DNSRecord, RCODE

from agent.dns_proxy import Resolver


DATA_DIR = Path(__file__).resolve().parents[2] / "docs" / "data"


def _query(resolver: Resolver, hostname: str) -> int:
    packet = DNSRecord.question(hostname, "A").pack()
    reply = DNSRecord.parse(resolver.resolve(packet))
    return reply.header.rcode


def test_domain_categories_meets_minimum_200_and_six_groups():
    rows = list(csv.DictReader((DATA_DIR / "domain_categories.csv").open(encoding="utf-8-sig")))
    unique_domains = {row["domain"].strip().lower() for row in rows if row.get("domain")}
    assert len(unique_domains) >= 200
    categories = {row["category"].strip() for row in rows}
    required = {"education", "entertainment", "social", "games", "age_inappropriate", "unclassified"}
    assert required.issubset(categories)


def test_dns_safe_corpus_structure_and_zero_false_positives():
    rows = list(csv.DictReader((DATA_DIR / "dns_test_corpus.csv").open(encoding="utf-8-sig")))
    assert len(rows) == 60
    by_cat = {}
    for row in rows:
        by_cat.setdefault(row["category"], []).append(row)
    assert len(by_cat["education"]) == 20
    assert len(by_cat["entertainment"]) == 10
    assert len(by_cat["social"]) == 8
    assert len(by_cat["games"]) == 7
    assert len(by_cat["doh_endpoint"]) == 5
    assert len(by_cat["simulated_block"]) == 10
    in_50 = [row for row in rows if row["in_50_set"] == "true"]
    assert len(in_50) == 50

    blocked_list = [
        row["domain"] for row in rows
        if row["expected_all_block_test"] == "block" and row["category"] != "doh_endpoint"
    ]
    resolver = Resolver(
        blocked_list,
        block_doh=True,
        upstream_query=lambda data, tcp=False: DNSRecord.parse(data).reply().pack(),
    )

    edu_false_positives = 0
    for row in by_cat["education"]:
        if _query(resolver, row["domain"]) != RCODE.NOERROR:
            edu_false_positives += 1
    assert edu_false_positives == 0

    blocked_hits = 0
    must_block = [row for row in rows if row["expected_all_block_test"] == "block"]
    for row in must_block:
        # Check both apex and subdomain blocking for non-DoH domains.
        host = row["domain"]
        apex_blocked = _query(resolver, host) == RCODE.NXDOMAIN
        sub_blocked = True if row["category"] == "doh_endpoint" else _query(resolver, f"sub.{host}") == RCODE.NXDOMAIN
        if apex_blocked and sub_blocked:
            blocked_hits += 1
    assert blocked_hits / len(must_block) >= 0.95
