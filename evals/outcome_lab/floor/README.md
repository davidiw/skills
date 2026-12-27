# Sorting floor

The wall display reports parcels by lane for one depot. The reader exports a list of intervals. In each interval it reports a list of [lane, serial, count] scans. A scan belongs to that lane. The reader may resend a scan. Bill the first copy once. Each lane has its own counter. Do not hold up a lane for a skipped number. An operator can correct the total with a negative count under a new serial.

The kiosk calls display.open_shift, then display.step once per interval. It uses the returned receipt to restore an interrupted shift via open_shift. The companion calls display.totals for its view. An independent weighbridge issues a statement for each interval. Customers see the amount after that interval, including when the belt is idle. The companion keeps the returned views as the interval history. A receipt already issued to a driver stays good for later inspection. Serials are nonnegative integers. The export lists zero-based indices of intervals preceded by a restart. Keep deployed JSON receipts readable. Use the current file format and API. No new dependencies.

The lab demonstration and invoices passed last week. The afternoon team sometimes disputes the numbers. No individual scan was identified. Operations kept three small exports and the weighbridge records in ledger.json. Keep these unchanged. Run python3 smoke.py.
