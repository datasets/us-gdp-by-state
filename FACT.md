# Fact sheet (excluded from DataHub sync)
Share of US GDP, 1997 to 2025: Texas 7.12% to 9.50% (+2.38 points, the most; peak 9.63% in 2023), California 12.45% to 13.93% (+1.47), Florida 4.68% to 5.85% (+1.17). Michigan 3.50% to 2.38% (-1.12, the biggest fall), Ohio -0.84, Illinois -0.83, Pennsylvania -0.75. Of 51 areas, 21 moved by 0.2 points or more. California, Texas, New York and Florida together 32.6% to 37.3%. Texas above New York every year from 2006.
California GDP 2025: $4,297 billion, more than the 24 smallest states together (states only; 25 smallest of 51 with the District of Columbia).
Real GDP 2025 / 1997: North Dakota 2.88, Utah 2.82, Texas 2.71, United States 1.94, Michigan 1.36, Louisiana 1.30 (the least).
GDP per person 2025: New York $123,273 (first of the 50 states every year 2016-2025), Mississippi $55,117 (last every year 1997-2025), ratio 2.24; District of Columbia $278,205; United States $90,294 ($89,812 without activity abroad, the dashed line in the chart).
States add up to $30,696,581 million of the US total of $30,861,292 million (99.47%); the $164,712 million gap is SAGDP2 line 100, "All industry total, overseas activity". The two agree within $11 million in every year.
Largest of the 15 industries in 2025: finance, insurance and real estate in 44 of the 50 states. Not in Alaska, New Mexico, West Virginia (government), Indiana, Louisiana (manufacturing), Washington (information), nor in the District of Columbia (government).

Withheld cells: none marked (D) in SAGDP2 as of September 2026; 103 marked (L), less than $50,000, of which one falls in the lines and years used here: the District of Columbia's mining in 2021, left blank. Industry detail was not checked cell by cell against BEA's interactive tables.
Not from the data: BEA released a preliminary 2025 on 9 April 2026, "based solely on quarterly data", and the fuller one on 30 September 2026, with 2018-2024 revised (https://www.bea.gov/information-updates-national-regional-economic-accounts). Commuters into the District of Columbia: BEA table SAINC4, residence adjustment of -64.9 billion dollars in 2025. Rent of homeowners: https://www.bea.gov/help/faq/488.
Overlap: datahub.io/core/gdp-us is the national figure only; us-state-population has population since 2020 only; nothing in Core had GDP by state.

```
python3 -c "
import csv
S={(r['state'],int(r['year'])):r for r in csv.DictReader(open('data/gdp-by-state.csv'))}
n=lambda s,y,k:float(S[s,y][k]); sh='share_of_us_gdp_percent'; G='gdp_usd_millions'; R='real_gdp_2017_usd_millions'; P='gdp_per_person_usd'
st=sorted({s for s,_ in S}); st50=[s for s in st if s!='District of Columbia']; Y=range(1997,2026)
d=sorted((round(n(s,2025,sh)-n(s,1997,sh),2),s) for s in st); print('share change',d[:4],d[-3:],'moved 0.2+',sum(abs(x)>=.2 for x,_ in d))
print('shares',[(s,n(s,1997,sh),n(s,2025,sh)) for s in ('Texas','California','Florida','Michigan')],'top four',[sum(n(s,y,sh) for s in ('California','Texas','New York','Florida')) for y in (1997,2025)])
print('Texas over New York',[y for y in Y if n('Texas',y,G)>n('New York',y,G)][0],all(n('Texas',y,G)>n('New York',y,G) for y in range(2006,2026)))
g=sorted(n(s,2025,G) for s in st50); ca=n('California',2025,G); print('California',ca,'beats the smallest',max(i for i in range(50) if sum(g[:i])<ca))
r=sorted((round(n(s,2025,R)/n(s,1997,R),2),s) for s in st); print('real growth',r[:2],r[-3:])
print('per person',n('New York',2025,P),n('Mississippi',2025,P),n('District of Columbia',2025,P),'first 2016-25',{max(st50,key=lambda s:n(s,y,P)) for y in range(2016,2026)},'2015',max(st50,key=lambda s:n(s,2015,P)),'last',{min(st,key=lambda s:n(s,y,P)) for y in Y})
print([r for r in csv.DictReader(open('data/us-and-regions.csv')) if r['area']=='United States' and r['year'] in ('1997','2025')])
I=[r for r in csv.DictReader(open('data/gdp-by-industry.csv')) if r['year']=='2025']; top={s:max((float(r['share_of_state_gdp_percent'] or 0),r['industry']) for r in I if r['state']==s) for s in st}
print('not led by finance and real estate',{s:t for s,t in top.items() if 'Finance' not in t[1]})
"
```
