import argparse
import os
from contextlib import contextmanager
from pathlib import Path

from wacc_estimator import WaccEstimator


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "DATA"
MIN_YEAR = 2001
MAX_YEAR = 2026

# Edit these values to run the file directly from PyCharm.
START_YEAR = 2017
END_YEAR = 2026
COUNTRIES = ['AND', 'ARE', 'AFG', 'ATG', 'AIA', 'ALB', 'ARM', 'AGO', 'ARG', 'ASM', 'AUT', 'AUS',
    'ABW', 'ALA', 'AZE', 'BIH', 'BRB', 'BGD', 'BEL', 'BFA', 'BGR', 'BHR', 'BDI', 'BEN',
    'BLM', 'BMU', 'BRN', 'BOL', 'BES', 'BRA', 'BHS', 'BTN', 'BVT', 'BWA', 'BLR', 'BLZ',
    'CAN', 'CCK', 'COD', 'CAF', 'COG', 'CHE', 'CIV', 'COK', 'CHL', 'CMR', 'CHN', 'COL',
    'CRI', 'CUB', 'CPV', 'CUW', 'CXR', 'CYP', 'CZE', 'DEU', 'DJI', 'DNK', 'DMA', 'DOM',
    'DZA', 'ECU', 'EST', 'EGY', 'ESH', 'ERI', 'ESP', 'ETH', 'FIN', 'FJI', 'FLK', 'FSM',
    'FRO', 'FRA', 'GAB', 'GBR', 'GRD', 'GEO', 'GUF', 'GGY', 'GHA', 'GIB', 'GRL', 'GMB',
    'GIN', 'GLP', 'GNQ', 'GRC', 'SGS', 'GTM', 'GUM', 'GNB', 'GUY', 'HKG', 'HMD', 'HND',
    'HRV', 'HTI', 'HUN', 'IDN', 'IRL', 'ISR', 'IMN', 'IND', 'IOT', 'IRQ', 'IRN', 'ISL',
    'ITA', 'JEY', 'JAM', 'JOR', 'JPN', 'KEN', 'KGZ', 'KHM', 'KIR', 'COM', 'KNA', 'PRK',
    'KOR', 'KWT', 'CYM', 'KAZ', 'LAO', 'LBN', 'LCA', 'LIE', 'LKA', 'LBR', 'LSO', 'LTU',
    'LUX', 'LVA', 'LBY', 'MAR', 'MCO', 'MDA', 'MNE', 'MAF', 'MDG', 'MHL', 'MKD', 'MLI',
    'MMR', 'MNG', 'MAC', 'MNP', 'MTQ', 'MRT', 'MSR', 'MLT', 'MUS', 'MDV', 'MWI', 'MEX',
    'MYS', 'MOZ', 'NAM', 'NCL', 'NER', 'NFK', 'NGA', 'NIC', 'NLD', 'NOR', 'NPL', 'NRU',
    'NIU', 'NZL', 'OMN', 'PAN', 'PER', 'PYF', 'PNG', 'PHL', 'PAK', 'POL', 'SPM', 'PCN',
    'PRI', 'PSE', 'PRT', 'PLW', 'PRY', 'QAT', 'REU', 'ROU', 'SRB', 'RUS', 'RWA', 'SAU',
    'SLB', 'SYC', 'SDN', 'SWE', 'SGP', 'SHN', 'SVN', 'SJM', 'SVK', 'SLE', 'SMR', 'SEN',
    'SOM', 'SUR', 'SSD', 'STP', 'SLV', 'SXM', 'SYR', 'SWZ', 'TCA', 'TCD', 'ATF', 'TGO',
    'THA', 'TJK', 'TKL', 'TLS', 'TKM', 'TUN', 'TON', 'TUR', 'TTO', 'TUV', 'TWN', 'TZA',
    'UKR', 'UGA', 'UMI', 'USA', 'URY', 'UZB', 'VAT', 'VCT', 'VEN', 'VGB', 'VIR', 'VNM',
    'VUT', 'WLF', 'WSM', 'XKX', 'XXA', 'YEM', 'MYT', 'ZAF', 'ZMB', 'ZWE'
]

TECHNOLOGY = "Solar PV"
CONCESSIONALITY = 3.8
CURRENCY_RISK = True
MERCHANT_RISK = False
OUTPUT = Path("technology-timeseries.csv")


@contextmanager
def working_directory(path):
    previous_directory = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous_directory)


def create_estimator():
    with working_directory(BASE_DIR):
        estimator = WaccEstimator(
            crp_data=DATA_DIR / "CRPs.csv",
            generation_data=DATA_DIR / "Ember Yearly Data 2026.csv",
            GDP=DATA_DIR / "GDPPerCapita.csv",
            tax_data=DATA_DIR / "CORPORATE_TAX_DATA.csv",
            ember_targets=DATA_DIR / "Ember_2030_Targets.csv",
            us_ir=DATA_DIR / "US_IR.csv",
            imf_data=DATA_DIR / "IMF_Projections.csv",
            collated_crp_cds=DATA_DIR / "Collated_CRP_CDS.xlsx",
        )
    return estimator


def create_mappings(estimator):
    country_data = estimator.crp_data.loc[
        estimator.crp_data["Country code"] != "ERP",
        ["Country", "Country code"],
    ]
    technology_data = estimator.calculator.tech_premiums.loc[
        estimator.calculator.tech_premiums["TECH"] != "OTHER",
        ["NAME", "TECH"],
    ]
    country_mapping = dict(
        zip(country_data["Country"], country_data["Country code"])
    )
    technology_mapping = dict(
        zip(technology_data["NAME"], technology_data["TECH"])
    )
    return country_mapping, technology_mapping


def resolve_selections(selections, mapping, selection_type):
    aliases = {
        str(name).casefold(): value
        for name, value in mapping.items()
    }
    aliases.update(
        {
            str(value).casefold(): value
            for value in mapping.values()
        }
    )

    resolved = []
    unknown = []
    for selection in selections:
        value = aliases.get(selection.casefold())
        if value is None:
            unknown.append(selection)
        elif value not in resolved:
            resolved.append(value)

    if unknown:
        available = ", ".join(sorted(str(name) for name in mapping))
        raise ValueError(
            f"Unknown {selection_type}: {', '.join(unknown)}. "
            f"Available {selection_type} names: {available}"
        )
    return resolved


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Calculate a cost-of-capital timeseries for one technology and "
            "one or more countries."
        )
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=START_YEAR,
        help=(
            f"First year to calculate ({MIN_YEAR}-{MAX_YEAR}); "
            f"default: {START_YEAR}."
        ),
    )
    parser.add_argument(
        "--end-year",
        type=int,
        default=END_YEAR,
        help=(
            f"Last year to calculate ({MIN_YEAR}-{MAX_YEAR}); "
            f"default: {END_YEAR}."
        ),
    )
    parser.add_argument(
        "--countries",
        nargs="+",
        default=COUNTRIES,
        help=(
            "Country names or ISO-style country codes, separated by spaces; "
            f"default: {', '.join(COUNTRIES)}."
        ),
    )
    parser.add_argument(
        "--technology",
        default=TECHNOLOGY,
        help=f"Technology name or code; default: {TECHNOLOGY}.",
    )
    parser.add_argument(
        "--concessionality",
        default=CONCESSIONALITY,
        choices=[str(value) for value in range(1, 11)] + ["Commercial Rate"],
        help="International public finance concessionality percentage.",
    )
    parser.add_argument(
        "--currency-risk",
        action="store_true",
        default=CURRENCY_RISK,
        help="Include exposure to currency risk.",
    )
    parser.add_argument(
        "--merchant-risk",
        action="store_true",
        default=MERCHANT_RISK,
        help="Include exposure to merchant risk.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT,
        help=f"Destination CSV path; default: {OUTPUT}.",
    )
    return parser.parse_args()


def validate_years(start_year, end_year):
    if start_year > end_year:
        raise ValueError("--start-year cannot be later than --end-year.")
    if start_year < MIN_YEAR or end_year > MAX_YEAR:
        raise ValueError(
            f"Years must be between {MIN_YEAR} and {MAX_YEAR}; "
            "future-year calculations are not implemented by "
            "calculate_technology_yearly."
        )


def main():
    args = parse_args()

    try:
        validate_years(args.start_year, args.end_year)
        estimator = create_estimator()
        country_mapping, technology_mapping = create_mappings(estimator)
        #countries = resolve_selections(
            #args.countries,
            #country_mapping,
            #"countries",
        #)
        countries = args.countries
        technology = resolve_selections(
            [args.technology],
            technology_mapping,
            "technologies",
        )[0]
    except ValueError as error:
        raise SystemExit(str(error)) from error

    results = estimator.calculate_technology_yearly(
        start_year=args.start_year,
        end_year=args.end_year,
        countries=countries,
        technologies=[technology],
        concessionality=args.concessionality,
        currency_risk=args.currency_risk,
        merchant_risk=args.merchant_risk,
    )
    technology_names = {
        code: name for name, code in technology_mapping.items()
    }
    results["Technology"] = results["Technology"].replace(technology_names)

    output_path = args.output.expanduser()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(output_path, index=False)
    print(
        f"Wrote {len(results)} rows for {len(countries)} countries "
        f"to {output_path.resolve()}"
    )


if __name__ == "__main__":
    main()
