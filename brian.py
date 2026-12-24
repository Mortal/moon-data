import datetime
import random
import string
from zoneinfo import ZoneInfo

import ephem


def main() -> None:
    tz = ZoneInfo("Europe/Copenhagen")
    ephem_date = ephem.Date(datetime.date(2000, 1, 1))
    cell: dict[int, dict[int, list[int]]] = {}
    ical: list[tuple[str, str, str]] = []
    seen = 0
    done = 0
    for i in range(12 * 10000):
        ephem_date = ephem.next_full_moon(ephem_date)
        try:
            utc_date = ephem_date.datetime()
        except ValueError:
            # "year must be in 1..9999, not 10000"
            break
        local_date = utc_date.replace(tzinfo=datetime.UTC).astimezone(tz)
        weekday = local_date.weekday()
        if weekday == 3:
            ex = cell.setdefault(local_date.month, {}).setdefault(local_date.day, [])
            if len(ex) == 0:
                seen += 1
            if len(ex) == 4:
                done += 1
            ex.append(local_date.year)
            if local_date.year < 2100:
                dtstart = local_date.strftime("%Y%m%d")
                utc_exact = utc_date.strftime("%Y-%m-%dT%H:%M:%SZ")
                local_exact = local_date.strftime("%Y-%m-%d %H:%M:%S")
                ical.append((dtstart, utc_exact, local_exact))
        if done == 366:
            break
    with open("brian-kronologisk.txt", "w") as ofp:
        for _, _, local_exact in ical:
            print(f"torsdag {local_exact}", file=ofp)
    with open("brian.txt", "w") as ofp:
        for month in sorted(cell):
            print("", file=ofp)
            for day in sorted(cell[month]):
                print(f"torsdag d. {day}/{month}:", *cell[month][day][:5], file=ofp)
    with open("brian2100.txt", "w") as ofp:
        for month in sorted(cell):
            print("", file=ofp)
            for day in sorted(cell[month]):
                years = [y for y in cell[month][day] if y <= 2100]
                if years:
                    print(f"torsdag d. {day}/{month}:", *years, file=ofp)

    now = datetime.datetime.now()
    today = now.strftime("%Y-%m-%d")
    dtstamp = f"{now:%Y%m%d}T000000Z"
    with open("brian.ics", "w") as ofp:
        ofp.write("""\
BEGIN:VCALENDAR
VERSION:2.0
CALSCALE:GREGORIAN
PRODID:-//TAAGEKAMMERET//Brianfodring//EN
""")
        for dtstart, utc_exact, _ in ical:
            uid = ''.join(random.Random(utc_exact).choices(string.ascii_lowercase + string.digits, k=50))
            description = f"Fuldmåne indtræffer {utc_exact}, beregnet med PyEphem {today}"
            ofp.write(f"""\
BEGIN:VEVENT
DTSTAMP:{dtstamp}
DTSTART;VALUE=DATE:{dtstart}
DURATION:P1D
SUMMARY:Brianfodring
DESCRIPTION:{description}
UID:brian{uid}@TAAGEKAMMERET.dk
END:VEVENT
"""
            )
        ofp.write("END:VCALENDAR\n")

if __name__ == "__main__":
    main()
