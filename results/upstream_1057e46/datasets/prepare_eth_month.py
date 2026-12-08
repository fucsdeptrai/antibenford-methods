"""Convert the authors' raw Ethereum exports using the reference notebook filters."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

EXPECTED = {
    2018: {"transactions": 4_279_799, "wallets": 1_761_571},
    2019: {"transactions": 6_128_061, "wallets": 2_199_347},
}


def prepare(source: Path, output: Path, year: int) -> None:
    stem = f"eth_jan{year}"
    derived_paths = {stem: output / f"{stem}.csv"}
    if year == 2019:
        derived_paths["eth_jan2019_week"] = output / "eth_jan2019_week.csv"
    temp_paths = {name: path.with_suffix(".csv.part") for name, path in derived_paths.items()}
    stats = {
        name: {"transactions": 0, "wallets": set(), "digit_counts": [0] * 9}
        for name in derived_paths
    }
    source_digest = hashlib.sha256()

    with source.open("rb") as raw:
        header = raw.readline()
        source_digest.update(header)
        assert header.strip() == b",from_address,to_address,tx_date,value", header
        month, week = temp_paths[stem].open("wb"), None
        try:
            if year == 2019:
                week = temp_paths["eth_jan2019_week"].open("wb")
            for handle in (month, week):
                if handle:
                    handle.write(b"source,target,amount\n")
            for row in raw:
                source_digest.update(row)
                _, sender, recipient, date, wei = row.strip().split(b",")
                if sender == recipient or len(wei) <= 18:
                    continue
                amount = wei[:-18]
                assert amount.isdigit() and 49 <= amount[0] <= 57, row
                output_row = b",".join((sender, recipient, amount)) + b"\n"
                month.write(output_row)
                info = stats[stem]
                info["transactions"] += 1
                info["wallets"].update((sender, recipient))
                info["digit_counts"][amount[0] - 49] += 1
                if week and b"2019-01-01" <= date <= b"2019-01-07":
                    week.write(output_row)
                    first_week = stats["eth_jan2019_week"]
                    first_week["transactions"] += 1
                    first_week["wallets"].update((sender, recipient))
                    first_week["digit_counts"][amount[0] - 49] += 1
        finally:
            month.close()
            if week:
                week.close()

    for name, info in stats.items():
        info["wallets"] = len(info["wallets"])
        info["source_sha256"] = source_digest.hexdigest()
        info["source_bytes"] = source.stat().st_size
        info["source_name"] = source.name
        if name == stem:
            assert all(info[key] == value for key, value in EXPECTED[year].items()), info
        temp_paths[name].replace(derived_paths[name])
        (output / f"{name}.json").write_text(json.dumps(info, indent=2) + "\n")
        print(name, info, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("year", type=int, choices=EXPECTED)
    args = parser.parse_args()
    prepare(args.source, args.output, args.year)
