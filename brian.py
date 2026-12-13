import datetime
from zoneinfo import ZoneInfo

import ephem


def main() -> None:
    tz = ZoneInfo("Europe/Copenhagen")
    ephem_date = ephem.Date(datetime.date(2000, 1, 1))
    cell: dict[int, dict[int, dict[int, list[int]]]] = {}
    for i in range(12 * 1000):
        ephem_date = ephem.next_full_moon(ephem_date)
        local_date = ephem_date.datetime().replace(tzinfo=datetime.UTC).astimezone(tz)
        cell.setdefault(local_date.month, {}).setdefault(local_date.day, {}).setdefault(local_date.weekday(), []).append(local_date.year)
    for month in sorted(cell):
        print("")
        for day in sorted(cell[month]):
            for weekday in sorted(cell[month][day]):
                if weekday == 3:
                    print(f"torsdag d. {day}/{month}:", *cell[month][day][weekday][:5])


if __name__ == "__main__":
    main()
