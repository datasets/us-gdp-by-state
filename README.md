Texas has grown from 7% of the US economy in 1997 to 9.5% in 2025, a bigger gain than any other state's. This dataset gives the gross domestic product (GDP) of all 50 states and the District of Columbia for every year since 1997: in current dollars, adjusted for inflation, per person and as a share of the country.

Updated annually, after the US Bureau of Economic Analysis (BEA) releases new state figures in spring and autumn (see Upkeep).

## What stands out

- **One dollar in seven comes from California.** Its economy was worth about $4.3 trillion in 2025, more than the 24 smallest states put together. California, Texas, New York and Florida now make up 37% of the US economy, up from 33% in 1997.
- **Texas overtook New York in 2006** and has stayed second ever since.
- **The old industrial states have lost the most ground.** Michigan went from 3.5% of the US economy to 2.4%, the biggest fall of any state. Ohio, Illinois and Pennsylvania come next.
- **Growth has been very uneven.** After inflation, North Dakota's economy is 2.9 times its 1997 size, Utah's 2.8 and Texas's 2.7. The country's has almost doubled. Louisiana's has grown by only 30%, the least of any state.
- **New York produced about $123,000 per person in 2025, Mississippi $55,000.** New York has led the 50 states every year since 2016. Mississippi has been last in every year of the series, measured in the dollars of each year.

## Data

### data/gdp-by-state.csv

One row per year for each state and the District of Columbia.

- `gdp_usd_millions`: GDP in millions of dollars at the prices of that year. Use it to compare states within a year.
- `real_gdp_2017_usd_millions`: GDP adjusted for inflation, in chained 2017 dollars. Use it for growth over time.
- `share_of_us_gdp_percent`: the state's share of US GDP.
- `population`, `gdp_per_person_usd`, `real_gdp_per_person_2017_usd`: residents at mid-year, and GDP per resident.

### data/us-and-regions.csv

The same columns for the United States and BEA's eight regions, kept in their own file so that no state is counted twice.

### data/gdp-by-industry.csv

Each state's GDP split into 15 broad industries, from 2021.

## Caveats

- **GDP per person is not income.** It measures what is produced in a place, including by commuters. That is why the District of Columbia, where many workers live in other states, shows $278,000 per person.
- **Recent years change.** A new year first appears in spring as a preliminary estimate, and a fuller one replaces it in the autumn. The 2025 figures are the fuller ones, from September 2026, when BEA also revised 2018 to 2024.
- **Inflation-adjusted figures don't add up.** Chained dollars can't be summed across states or industries. They also use national prices, so they don't show how cheap or expensive a state is.
- **The states add up to a little less than US GDP,** 99.5% of it in 2025. The rest is the armed forces and other federal activity abroad.
- **Real estate includes homeowners.** GDP [counts the rent](https://www.bea.gov/help/faq/488) that owners would pay for their own homes, which helps make finance, insurance and real estate the largest industry in 44 of the 50 states.

For the national figure alone, over a longer period, see [US GDP](https://datahub.io/core/gdp-us).

## Source and licence

Source: US Bureau of Economic Analysis, [GDP by State](https://www.bea.gov/data/gdp/gdp-state), tables SAGDP1 and SAGDP2, last updated 30 September 2026. Population is from table SAINC1 (Census Bureau estimates). Both come from BEA's [bulk files](https://apps.bea.gov/regional/downloadzip.htm), retrieved 23 December 2026. Shares and figures per person are calculated here. The tables as downloaded are in [`archive/`](https://github.com/datasets/us-gdp-by-state/tree/main/archive).

Licence: US public domain. BEA's [linking policy](https://www.bea.gov/about/policies-and-information/linking) says that "unless stated otherwise, the information posted on the BEA Web site is in the public domain and may be used or reproduced without specific permission." Please credit BEA. Reshaped by DataHub; BEA does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-gdp-by-state/blob/main/.github/workflows/update.yml) downloads the tables in January, April and October. The build stops if columns or units change, a state or year is missing, or the states and industries don't add up. It also stops if BEA moves its base year on from 2017, since the column names must then change. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
