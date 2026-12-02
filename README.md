# Certificate Expiry Calendar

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
