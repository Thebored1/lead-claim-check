import random,json
random.seed(777)
first="Ada Bruno Celine Dario Elif Fabian Greta Hassan Ilse Joao Katya Leon Mirela Nils Oksana Pavel Quentin Rosa Stefan Thea Umar Viktor Wanda Xavier Yara Zoltan Aisha Björn Chiara Dmitri Esther Farid Giulia Henrik Imani Jorge Kirsten Liam Maeve Noor Otto Paula Ravi Sofia Tariq Ursula Vera Wim".split()
comp="Altiro Brennick Caldora Draymont Elvanta Fjordex Gravenhall Hexaly Inkubo Jarrow Kolvane Lumeris Mosswell Nexbury Orlando-Tek Pinnar Quillon Ravelin Sorrento Labs|Thornfield Umbrio Vaxley Wrenly Xantor Yewdale Zephyra Ambrel Bluefin Works|Cartana Dovetail Systems|Emberly Foxmoor Glasspoint Hollis Reed|Ivorix Juniper Lane|Kestane Larkhill Meridon Northcape Oakhurst Data|Parallax Rowanda Silverline Tamarin Upstream Nine|Verity Oak|Windmere Yarrow Zenbury"
import re
comp=[c.strip() for part in comp.split('|') for c in ([part] if part in("Juniper Lane","Verity Oak") else re.split(r' (?!(?:Labs|Works|Systems|Data|Nine|&|Reed|Lane|Oak)\b)',part)) if c.strip()]
titles=["Head of Sales","VP Sales","Chief Revenue Officer","Sales Manager","SDR Manager","Director of Growth","Head of Partnerships","VP Marketing","Founder","CEO","Regional Sales Lead","Head of Business Development","Inside Sales Manager","Director of Demand Generation","Sales Operations Manager","Chief Commercial Officer","Account Executive Team Lead","Head of Customer Success","Enterprise Sales Director","Managing Director"]
inds=["cybersecurity","food packaging","dental equipment","payroll software","solar installation","insurance brokerage","commercial real estate","recruitment","textile manufacturing","e-commerce tools","veterinary supplies","construction software","travel booking","biotech","facility management","automotive parts","telecoms","education technology","wine import","industrial robotics","legal services","video games","water treatment","fleet leasing"]
locs=["Milan, Italy","Warsaw","Toronto","Dublin, Ireland","Lyon, France","Bangalore","Austin, Texas","Zurich","Helsinki","Cape Town","Melbourne","Brussels","Manchester, UK","Cologne, Germany","Tallinn","Porto, Portugal","Chicago","Singapore","Athens","Bergen, Norway","Krakow","Montreal","Leeds","Denver, Colorado"]
summ=["Spent {n} years at {c} before joining {me}.","Previously sales lead at {c}. Speaks Spanish and Dutch.","Leads a team across {n} markets. Hosts a podcast about outbound sales.","Built the partner programme from scratch. Former teacher.","Focused on mid-market accounts. Wrote a guide to discovery calls.","Started as an SDR and worked up. Trained as an engineer."]
desc=["{me} works with around {k} customers in {n} countries.","{me} was founded in {y}. It opened an office in {l} last year.","{me} raised a Series {s} in {y2}. Sells mostly through resellers.","{me} launched a new product line in {y2} for smaller businesses.","{me} acquired {c} in {y2}.","Family-owned since {y}. {me} is hiring sales staff."]
random.shuffle(first);random.shuffle(comp)
L=[]
for i in range(48):
    me=comp[i%len(comp)];o=random.choice([c for c in comp if c!=me]);emp=int(round(random.choice([12,28,45,63,90,130,175,240,310,420,560,780,1100,1900,3400])*random.uniform(.9,1.12)))
    m=random.choice([1,2,3,4,6,8,11,14,18,23,26,33,40,52,75,110])
    r=dict(id=f"v{i}",first_name=first[i%len(first)],company=me,title=random.choice(titles),employees=emp,sales_team=max(2,int(emp*random.choice([.04,.07,.1,.15,.2]))),months_in_role=m,new_in_role=m<=3,location=random.choice(locs),industry=random.choice(inds))
    g=random.choice([-35,-22,-14,-9,-4,3,6,10,17,28,33,50,75,100,140]);k=random.random()
    if k<.5:r["company_growth_6m_pct"]=g
    else:r["company_growth_1y_pct"]=g
    if k>.85:r["company_growth_6m_pct"]=random.choice([-10,-5,4,8,12])
    f=dict(me=me,c=o,n=random.randint(2,9),k=random.choice([40,200,900,3000]),y=random.randint(1974,2019),y2=random.choice([2024,2025,2026]),l=random.choice(locs).split(',')[0],s=random.choice("ABC"))
    if random.random()<.6:r["summary"]=random.choice(summ).format(**f)
    if random.random()<.6:r["company_description"]=random.choice(desc).format(**f)
    if random.random()<.25:r.pop(random.choice(["sales_team","employees","months_in_role","location"]))
    if "months_in_role" not in r:r.pop("new_in_role",None)
    L.append(r)

import re
extra="Frankfurt;Hanover;Madrid;Bordeaux;Trondheim;Birmingham;Seattle;Tampere;Naples;Bristol;Kaunas;Melbourne;Leipzig;Antwerp;Valencia;Turin;Osaka;Philadelphia;Lyon;Edinburgh;Malmö;Graz;Pune;Wroclaw;Lisbon;Stockholm;Vienna, Austria;Copenhagen;Budapest;Oslo;Rome;Ottawa;Seoul;Mumbai;Lagos;Mexico City;Hamburg;Rotterdam;Glasgow;Boston;Sao Paulo;Prague;Gdansk;Auckland;Dubai;Barcelona;Geneva;Nairobi".split(";")
T2=["SDR Manager","VP Sales Development","Country Manager","Head of Demand Generation","Founder","Director of Sales Operations","Chief Commercial Officer","Head of Telesales","Partnerships Director","VP Growth","Area Sales Manager","Head of Enterprise Sales"]
T_x=["Head of Sales","VP Sales","Sales Director","Head of Outbound","Head of Business Development","SDR Team Lead","VP Marketing","Head of Partnerships","CEO","Head of Sales Development","VP Commercial","Regional Sales Director"]
T_old=["VP Revenue Operations","Head of Marketing Operations","Sales Development Manager","Head of Channel Sales","Director of Customer Success","Head of Inside Sales","Chief Marketing Officer","Outbound Team Lead","Head of Growth Marketing","Commercial Director","VP Field Sales","Head of Key Accounts"]
L=L[:24]
for i,r in enumerate(L):
    r["location"]=extra[i] if "location" in r else None
    if r["location"] is None:r.pop("location")
    old=r["company"];r["title"]=T2[i%12];r["company"]="Almanor Bridgewell Castlemere Dewpoint Edgerton Finchley Greywater Hartwell Islington Jubilee Knightsbridge Lakeshore Millbrook Newhaven Oakridge Primrose Queensway Ridgeline Southgate Thistle Uplands Vineyard Willowby Zenith".split()[i]
    for k in("summary","company_description"):
        if k in r:r[k]=r[k].replace(old,r["company"])
for r in L:
    r.setdefault('company_growth_6m_pct',random.choice([-12,-6,4,9,16,24]));r.setdefault('company_growth_1y_pct',random.choice([-15,-5,7,18,30,55]))
json.dump({r["id"]:r for r in L},open('data/leads5.json','w'),indent=1)
for w in range(4): json.dump(L[w*6:w*6+6],open(f'data/leads_v{w}.json','w'),indent=1)
