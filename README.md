# Certificate Expiry Calendar

Review certificate renewals with your PKI team. Status 1 means a migration review is due or a plan is missing.

## Use in CI or automation

From the repository root, run the bundled example:

```sh
python3 pqc_review.py examples/certificates.csv examples/pqc-plans.csv --as-of 2028-02-28
```

Flags in the returned JSON:

```text
payroll-proxy: review_window_open
signing-service: missing_plan
```

## Usage details

Produce an upcoming renewal report from an existing CSV inventory. Use it for internal certificates, disconnected devices or services whose renewal dates are tracked manually. Python 3.9+ is sufficient.

    python3 tool.py certificates.csv --days 30
    python3 tool.py examples/certificates.csv --days 7 --as-of 2028-02-28

The inventory must have a unique label per certificate:

    name,expires
    payroll-proxy,2028-02-29
    signing-service,2028-06-10

The JSON array is sorted by days remaining. Negative numbers mean overdue, zero means due on the reference date, and the final day of the window is included. Exit codes are 0 for an empty report, 1 when renewals need attention and 2 for invalid input. The default reference date is today in UTC.

This reports dates from your inventory. It does not discover certificates, contact servers, inspect certificate chains, send notifications or track time-of-day expiry. Schedule it with your existing job runner and keep your inventory current.

Run the tests with `python3 -m unittest -v`.

## Plan a post-quantum migration review

Certificate renewal is a practical checkpoint for PKI teams to review issuer support, client interoperability and rollback testing. Pair your existing certificate inventory with a CSV of review owners, estimated preparation times in calendar days and evidence references (for example, an internal lab-test ticket).

    python3 pqc_review.py examples/certificates.csv examples/pqc-plans.csv --as-of 2028-02-28

The example flags payroll-proxy for review because its renewal is one day away and its team needs 30 days. It also flags signing-service because nobody supplied a plan. The JSON output includes every expected certificate, ordered by expiry. Exit 0 means no planning flags, 1 means follow-up is due and 2 means invalid input. Lead times are your team's estimates. Keep internal inventories local.

This is a scheduling aid. Evidence references are operator-supplied and unverified. Certificate records alone cannot establish which key exchange a TLS connection negotiated, whether clients interoperate, or whether an application is quantum-safe. [NIST migration guidance](https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/)
