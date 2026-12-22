# Research plan

Date: 2026-12-22

## Question

Did Alberta's rent prices rise faster than its population from 2015 to 2025?

The project owner chose this question on 2026-12-22 by approving a plan that named "the Alberta rent and population question". The wording and the years come from an earlier trial.

## What I already knew

An earlier trial on the same two tables found that rent prices rose 26.9% and population rose 21.1%. This plan was therefore not written blind. The independent checker does not receive those figures.

## Design

- **Purpose.** Description. The study compares two growth rates. It does not test whether population growth raised rents.
- **Readers.** Analysts who want to see what a finished project looks like.
- **Rent prices.** The Rent component of the Consumer Price Index for Alberta, annual average, 2002 = 100, table 18-10-0005-01.
- **Population.** All ages and genders in Alberta on July 1, table 17-10-0005-01. July 1 falls in the middle of the year that the annual average covers.
- **Primary comparison.** Percentage change from 2015 to 2025 in each series. The answer is yes if rent prices rose by a larger percentage.
- **Missing data.** Any missing year stays blank. A missing 2015 or 2025 value stops the comparison.

## What could change the answer

| Rival explanation or error | Check | What would count against a plain yes |
| --- | --- | --- |
| The start year decides the answer | Repeat with every start year from 2010 to 2020, ending in 2025 | Population grew faster from some start years |
| The end year decides the answer | Repeat with every end year from 2016 to 2025, starting in 2015 | Rent prices led only at the end |
| Rent prices rose only because all prices rose | Compare the Rent component with the All-items index | Rent rose by less than All-items |
| Definitions changed during the period | Read the publisher's notes for both tables | A note says the series cannot be compared over time |
| The 2025 population will be revised | Find how much the 2025 figure would have to change to reverse the answer | A plausible revision is large enough |

## Limits set in advance

The index measures price change for a fixed quality of dwelling. It does not measure average rent in dollars, rents on vacant units alone, or affordability. No claim about cause will be made.

## Changes after seeing the results

- **2026-12-22, end years.** The end-year check reversed the answer for every end year from 2016 to 2023. The primary comparison stays the same, and the report states the reversal in Key Findings, the figure caption and the conclusion.
- **2026-12-22, new method.** Table note 32 says Statistics Canada changed its rent method in January 2019. The report now also gives the 2019 to 2025 comparison, which uses only the new method. This check was added after seeing the start-year results.
- **2026-12-22, definition.** The downloaded table does not define the rent index. The description in the report comes from Statistics Canada's paper 62f0014m2019002, read online on this date. The site refused a scripted download, so no copy is saved in `evidence/`.

## Decision for each claim

| Claim | Evidence | Decision |
| --- | --- | --- |
| Rent prices rose faster, 26.9% against 21.1% | An independent calculation from the original files matched. All start years from 2010 to 2020 agree. The 2025 population would have to be 4.8% higher to reverse it. | Publish. High confidence in the direction. |
| Population led until 2023 | The independent end-year table matched | Publish beside the main finding |
| Rent prices rose less than All-items, 26.9% against 28.8% | The independent calculation matched | Publish |
| Population growth raised rents | Not tested | Withhold |
