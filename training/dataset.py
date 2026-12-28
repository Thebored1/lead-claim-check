import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json,glob,random,re,copy,os
from facts import facts,canon,encode,quantities
LAB={"true":0,"no_claim":1,"contradicted":2,"invented":3}
CAT={"title","location","industry"};TXT={"summary","company_description"}
leads={**json.load(open("data/leads.json")),**json.load(open("data/leads2.json")),**json.load(open("data/leads3.json")),**json.load(open("data/leads4.json")),**json.load(open("data/leads5.json")),**json.load(open("data/leads6.json"))}
def load():
    rows=[]
    for f in sorted(glob.glob(f"data/[{os.environ.get('SETS','wxyzvu')}]*.jsonl")):
        for l in open(f):
            if l.strip():
                r=json.loads(l);r["src"]=f
                if r["lead"] not in("k0","k1","k12","k13"):rows.append(r)  # same job titles as the sealed exam
    return rows
CITY=["Milan","Oslo","Berlin","Madrid","Dublin","Toronto","Seville","Riga","Vienna","Prague","Boston","Pune","Basel","Turin","Ghent","Malmö","Leipzig","Nantes","Utrecht","Glasgow"]
TIT=["Head of Sales","VP Sales","Sales Director","SDR Manager","Head of Marketing","CEO","VP Revenue Operations","Head of Partnerships","Chief Revenue Officer","Finance Director","Head of Business Development","Country Manager","Head of Outbound","Customer Success Lead"]
IND=["packaging","HR software","medical devices","solar energy","insurance","logistics","cybersecurity","online education","dental supplies","recruitment","textiles","biotech","wind energy","legal tech","food service","telecoms"]
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split();TENS="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def words(n):
    if n<20:return ONES[n]
    if n<100:return TENS[n//10]+("-"+ONES[n%10] if n%10 else "")
    if n<1000:return ONES[n//100]+" hundred"+(" and "+words(n%100) if n%100 else "")
    return words(n//1000)+" thousand"+(" "+words(n%1000) if n%1000 else "")
SMALLT=["You have a small sales team","It's a compact sales team you run","Your handful of reps","A lean little sales team like yours"]
BIGT=["You have a huge sales team","Your sales team is enormous","With an army of reps like yours","A sales floor as big as yours"]
PROD=["Listwright","Pruno","CleanPipe","Evaboot","RowKeeper","Tidylead","Contactly","ScrubHub","Leadfold","DataBroom","Verimail","Sortable","Polishr","ListForge","Rowan","Freshbook AI"]
def sender(R):
    p=R.choice(PROD);t=R.choice(["{p} exports leads from Sales Navigator and cleans the list for you.","{p} turns a Sales Navigator search into a clean file.","{p} checks every email in your CSV.","We built {p} so reps can spend less time fixing spreadsheets.","{p} was made for people who would rather sell than copy and paste.","I wanted to introduce what we do at {p}.","At {p} we tidy lead lists.","{p} plugs into HubSpot and Salesforce and removes duplicates.","Our tool turns a LinkedIn search into a tidy, ready-to-use file.","We built our tool so nobody has to scrub a CSV by hand.","{p} pulls fresh contacts from Sales Navigator without messy exports.","Can I show you how {p} works?","I'm the founder of {p}, a small tool for clean contact lists.","Teams use {p} to verify emails before a campaign.","Can I share how other teams tidy up their Sales Navigator exports?","{p} finds missing phone numbers in seconds."]).format(p=p)
    return t
def nextgen(R):
    """anyone in sales has a next campaign: that is not a claim. A particular one is."""
    C=R.choice
    if R.random()<.6:
        a=C(["Before your next campaign goes out","Ahead of your next campaign","When you start your next campaign","Before you send the next sequence","The next time you build a list","Whenever you plan a new outreach push","Before you kick off another campaign","If you're planning a campaign this quarter","If you happen to be hiring reps this year","If you ever open a new office","Should you be adding SDRs this quarter","Next time you launch a campaign","If a new campaign is on the cards","Before the next round of cold calls","Before you launch another sequence","If you are recruiting for the sales team","If growth is on the agenda this year","For your next outbound push"])
        b=C(["a tidy list saves hours","it helps to check the emails first","clean data pays for itself","we can check the contacts for you","ten minutes on the list is time well spent","it's worth removing the duplicates","good contact data makes ramp-up quicker","a verified list cuts the bounces","I can send a free sample"]);return a+", "+b+".",1
    a=C(["Before you launch the {c} campaign in {m}","Now that your {m} campaign is live","Since your last campaign bounced so badly","Before the two new SDRs start in {m}","Now that you're hiring in {c}","Before you open the {c} office","After the {m} campaign you ran in {c}","With your product launch set for {m}","Since you paused outbound in {m}","As you prepare the {c} launch"]).format(c=C(CITY),m=C(["January","March","May","September","October","the spring","the autumn"]))
    return a+", "+C(["a tidy list would save hours","it helps to check the emails first","we can check the contacts for you","it's worth removing the duplicates"])+".",3
def pitch(R):
    """what the sender's product does for the reader: never a claim about them"""
    C=R.choice;who=C(["your SDRs","your reps","your team","your salespeople","your sales team","your people","your sellers","you","your BDRs","the team"]);p=C(PROD+["We","Our tool","Our service","Our platform"])
    s="" if p=="We" else "s";a=C(["turn{s} Sales Navigator searches into clean lists with verified emails","clean{s} and verif{y} every contact","remove{s} duplicates and fill{s} in missing numbers","export{s} leads into tidy files","check{s} every email before it is sent","merge{s} messy spreadsheets into one list","keep{s} contact records up to date","take{s} the manual work out of list building"]).format(s=s,y="y" if p=="We" else "ies")
    b=C(["{w} stop building lead lists by hand","{w} can spend the day selling","{w} never have to copy and paste again","{w} get back hours every week","{w} only call numbers that work","{w} spend less time on spreadsheets","{w} start each morning with a clean list","{w} can focus on calls","{w} no longer chase dead emails","nothing bounces and {w} can get on with selling"]).format(w=who)
    k=R.random()
    if k<.55:return f"{p} {a}, so {b}."
    if k<.7:return f"{p} {a}."
    if k<.8:return f"With {p if p not in('We','Our tool','Our service','Our platform') else 'us'}, {b}."
    if k<.9:return C(["Would it help if {b}?","Imagine if {b}.","The idea is simple: {b}.","That way {b}.","The result is that {b}."]).format(b=b)
    return C(["Lead lists for the Acme SDR team","A cleaner list for the Acme sales team","Clean lists for Acme","Quick idea for Acme","Worth a 15-minute call to see if it fits Acme?","Would a short demo be useful for the team at Acme?","Could this save the Acme team some time?","Verified emails for Acme's reps","Idea for your SDR team"])
GEO=[("Lisbon","Portugal","Portuguese"),("Stockholm","Sweden","Swedish"),("Madrid","Spain","Spanish"),("Dublin","Ireland","Irish"),("Vienna","Austria","Austrian"),("Copenhagen","Denmark","Danish"),("Warsaw","Poland","Polish"),("Milan","Italy","Italian"),("Toronto","Canada","Canadian"),("Lyon","France","French"),("Hamburg","Germany","German"),("Nairobi","Kenya","Kenyan"),("Mumbai","India","Indian"),("Bergen","Norway","Norwegian"),("Seoul","South Korea","Korean"),("Rotterdam","Netherlands","Dutch"),("Glasgow","Scotland","Scottish"),("Chicago","United States","American")]
CAPS={"Lisbon","Stockholm","Madrid","Dublin","Vienna","Copenhagen","Warsaw","Nairobi","Seoul"}
DEPT=["sales","marketing","revenue operations","marketing operations","customer success","partnerships","business development","outbound","finance","HR","product","inside sales","field sales","demand generation"]
def synth2(R):
    r=rlead(R);ok=R.random()<.5;k=R.choice(["size","geo","geo","dept","dept","flat","mild","mild"]);C=R.choice
    if k=="size":
        s=C([3,5,7,45,60,90]);r["sales_team"]=s;r["employees"]=s*C([6,10,15]);small=s<=8
        t=C(SMALLT if small==ok else BIGT)
        if t.startswith(("Your handful","A ","With")):t+=C([" must stay busy"," needs good data"," can't waste a morning on bad numbers"])
        if t.startswith("With"):t=t.replace(" must"," lists must")
    elif k=="geo":
        c=C(GEO);r["location"]=c[0];o=c if ok else C([g for g in GEO if g!=c]);cap=o[0] in CAPS
        t=C(["You're based in {1}","How is life in {1}","Selling from {1} suits a team like yours","A {2} company like Acme cares about local contacts","Your {2} team probably knows the local market","Running sales in {1} must keep you busy"]+(["Being in {1}'s capital has its perks","How are things in the {2} capital","You work out of the capital of {1}"] if cap else [])).format(*o)
    elif k=="dept":
        a,b=R.sample(DEPT,2);p=C(["Head of {}","Director of {}","VP {}"]);r["title"]=p.format(a.title() if a!="HR" else a);d=a if ok else b
        if not ok and (a in b or b in a or {a,b}<={"outbound","sales","inside sales","field sales","business development"} and "sales" in(a,b)):return synth2(R)
        t=C(["You run {} at Acme","As the person leading {}, you see the lists first","Since you look after {}, I thought of you","Leading {} at a company like Acme can't be simple","You head up {}","Two people told me {} is a hard job, and you do it daily","As someone in charge of {}, you'll know the pain"]).format(d)
    else:
        g=C([-35,-20,-12,-8,-6,-4,4,6,8,12,20,35,60]);[r.pop(x,None) for x in("company_growth_6m_pct","company_growth_1y_pct")];six=R.random()<.5;r["company_growth_6m_pct" if six else "company_growth_1y_pct"]=g;w="half year" if six else "year"
        if k=="flat":
            if abs(g)<8:return synth2(R)
            ok=False;t=C(["Growth has been flat at Acme this "+w,"Acme has held steady at the same size","Headcount hasn't moved at Acme over the past "+w,"Acme is basically the same size as a "+w+" ago","Things have been stable at Acme, no real change in headcount","With numbers unchanged over the "+w,"Acme is basically flat this "+w,"Headcount has barely moved in the last "+w,"Acme has stayed level for a "+w,"No growth and no cuts at Acme this "+w,"Acme has been treading water on headcount"])
        else:
            up=(g>0)==ok;ad=("a bit","slightly","a little") if abs(g)<10 else ("clearly","noticeably","quite a bit") if abs(g)<30 else ("sharply","a great deal","a lot")
            t=C(["Acme has expanded {} over the past {}","Your company has grown {} in the last {}","Headcount is up {} on a {} ago","You've been adding people {} over the {}"] if up else ["Acme has contracted {} over the past {}","Your company has shrunk {} in the last {}","Headcount is down {} on a {} ago","The team has got {} smaller over the {}","Acme has slimmed down {} this {}"]).format(C(ad),w)
    t+=C([".",", so I'll be brief.",", so clean lists probably matter.",", right?",", which is why I'm writing.","."]);return r,t,0 if ok else 2
LEADIN=["As {title}, ","As {title} in {city}, ","With {s} people in sales, ","Running a team of {s}, ","After {m} months in the job, ","At a company of {e} people, ","Being in {ind}, "]
def splice(R,t,L,M_ok):
    """true (or false) opening + another writer's sentence"""
    M=dict(L);f={}
    W=L if M_ok else {**L,"title":R.choice([x for x in TIT if not set(x.split())&set(str(L.get("title")).split())-{"Head","of","VP"}] or ["Janitor"]),"employees":int((L.get("employees") or 50)*R.choice([.3,3,5]))+1,"sales_team":int((L.get("sales_team") or 5)*R.choice([3,5]))+1,"months_in_role":int((L.get("months_in_role") or 6)*4)+5,"location":R.choice([c for c in CITY if c not in str(L.get("location"))]),"industry":R.choice([x for x in IND if x!=L.get("industry")])}
    ch=[x for x in LEADIN if all((k not in x) or L.get(v) for k,v in (("{title}","title"),("{city}","location"),("{s}","sales_team"),("{m}","months_in_role"),("{e}","employees"),("{ind}","industry")))]
    if not ch:return None
    h=R.choice(ch).format(title=W.get("title"),city=str(W.get("location")).split(",")[0],s=W.get("sales_team"),m=W.get("months_in_role"),e=W.get("employees"),ind=W.get("industry"))
    b=t if re.match(r"(?:I|Acme|Alex|[A-Z]\w*[A-Z])\b",t) else t[0].lower()+t[1:]
    return h+b
def rlead(R):
    e=int(R.choice([15,40,70,110,180,260,400,650,1200,3000])*R.uniform(.8,1.25));m=R.choice([1,2,3,5,8,10,14,16,20,27,31,38,46,60,84]);g=R.choice([-40,-25,-18,-12,-8,-5,5,8,12,20,30,40,55,80,120])
    r=dict(first_name="Alex",company="Acme",title=R.choice(TIT),employees=e,sales_team=max(3,int(e*R.choice([.05,.08,.12,.2]))),months_in_role=m,new_in_role=m<=3,location=R.choice(CITY),industry=R.choice(IND))
    r[R.choice(["company_growth_6m_pct","company_growth_1y_pct"])]=g
    if R.random()<.4:
        o=R.choice([3,6,9,15,22,35,50])*(1 if (g>0)==(R.random()<.7) else -1)
        for c in("company_growth_6m_pct","company_growth_1y_pct"):r.setdefault(c,o)
    if R.random()<.3:r["title"]=R.choice(["SDR Manager","VP Sales Development","Head of Sales Development","Sales Development Lead","Director of Business Development","BDR Team Lead"])
    if R.random()<.35:r["summary"]=R.choice(["Building outbound teams across {} countries. {} at Acme.","{1} at Acme.","Leads a team in {} countries."]).format(R.randint(2,12),r["title"])
    if R.random()<.25:r["headline"]=r["title"]+" | Acme"
    if R.random()<.2:r["company_description"]="Acme builds "+R.choice(["scheduling software for mid-sized manufacturers","tools for warehouses","billing software for clinics","an app for field engineers"])+"."
    return r
TAIL=[", so I'll keep this short.",", so clean lists must matter.",", which is why I'm writing.","."," and bad data adds up."," and I had a quick question.",", if I read that right.",", so every hour counts."]
PRE=["","","","I saw that ","I know ","Given that ","Seeing that ","I gather ","From what I can see, "]
def num(n,R):
    if R.random()<.5:return words(n)
    return f"{n:,}" if R.random()<.5 else str(n)
def rnd(n,R):
    k=10**max(0,len(str(n))-2);return max(1,round(n/k)*k)
def synth(R,r=None):
    r=r or rlead(R);ok=R.random()<.5;kind=R.choice(["staff","sales","both","job","job","growth","growth","place","title","ind","share","bound"]);e,s,m=r["employees"],r["sales_team"],r["months_in_role"]
    far=lambda n:max(2,int(n*R.choice([.3,.45,.6,1.6,2.2,4])+R.choice([0,1])))
    C=R.choice
    if kind=="staff":
        v=e if ok else far(e);a=C(["","about ","around ","roughly "]);v=rnd(v,R) if a else v
        t=C(["Acme has {} people","there are {} of you at Acme","you're a company of {} people","Acme employs {} people","a {}-person company like Acme needs good data","with {} staff, Acme is a good size for us","keeping {} colleagues supplied with leads takes work"]).format(a+num(v,R))
    elif kind=="sales":
        v=s if ok else far(s)
        if not ok and v==s:v=s+4
        t=C(["you have {} people in sales","your sales team is {} strong","there are {} of you selling","you look after {} reps","a sales team of {} is a nice size","your {} salespeople all need clean contacts","with {} sellers sharing one list, mistakes spread"]).format(num(v,R))
    elif kind=="both":
        a,b=(e,s) if ok else C([(far(e),s),(e,far(s)+3),(s,e)])
        t=C(["{} of your {} people work in sales","Acme has {1} staff and {0} of them sell","a sales team of {} in a company of {} is lean","{} sellers out of {} employees is a decent share"]);t=t.format(num(b,R),num(a,R)) 
    elif kind=="job":
        if R.random()<.35:
            new=m<=3;claim=new if ok else not new
            if 3<m<12:claim=False;ok=True
            t=C(["you're new to the job","you've only just started as "+r["title"],"you recently took over as "+r["title"],"you're still settling in","congratulations on the new role"] if claim else ["you're no newcomer to the job","you've been in the job for a good while","you've had plenty of time to settle in","you know the role well by now"])
        else:
            v=m if ok else max(1,int(m*C([.2,.35,2.5,4])))
            if not ok and abs(v-m)<3:v=m+12
            yr=v>=18 and R.random()<.7
            if yr and v>=24 and R.random()<.5:p=words(v//12)+" years"
            elif yr:
                h=round(v/6)/2;p=(words(int(h))+(" and a half" if h%1 else "")+" years") if h!=1.5 else C(["a year and a half","eighteen months"])
                if ok and abs(h*12-m)>.1*m:p=f"{m} months"
            elif v<=3 and R.random()<.4:p=C([f"{words(int(v*4.35))} weeks"])
            else:p=f"{num(v,R)} month"+("s" if v>1 else "")
            t=C(["you've been "+r["title"]+" for {}","you're {} into the job","you've spent {} in the role","after {} as "+r["title"]+", you know the ropes","{} in the job teaches you a lot about bad lists"]).format(p)
    elif kind=="growth":
        g=r.get("company_growth_6m_pct",r.get("company_growth_1y_pct"));w=C(["six months","half a year"]) if "company_growth_6m_pct" in r else C(["a year","twelve months","the last year"])
        both=[r.get(c) for c in("company_growth_6m_pct","company_growth_1y_pct") if r.get(c)]
        if len(both)==2 and not ok and R.random()<.4 and abs(both[0]-both[1])>4:
            t=C(["Acme {} {}% in six months","Acme {} {} percent over the last half year"]).format("grew" if both[1]>0 else "shrank",abs(both[1]))
        elif R.random()<.5 and all((x>0)==(g>0) for x in both):
            up=(g>0)==ok;t=C(["Acme has grown over "+w,"Acme is getting bigger","headcount at Acme is up","you're adding people","Acme has more staff than it did "+w.replace("the last year","a year")+" ago","growth at Acme has been strong"] if up else ["Acme has shrunk over "+w,"Acme is smaller than it was","headcount at Acme is down","Acme has lost people","Acme has fewer staff than it did "+w.replace("the last year","a year")+" ago","times have been leaner at Acme"])
        else:
            a=abs(g)
            if ok:up,v=g>0,a
            else:
                k=R.random();up,v=((g<0),a) if k<.4 else ((g>0),far(a)+7)
                if k>.8:v=a;up=g>0;w=C(["three years","a month","five years","two weeks"])
            t=C(["Acme {0} {1}% in {2}","Acme {0} by {1} percent over {2}","a company that {0} {1}% in {2} has other worries"]).format("grew" if up else "shrank",v,w)
    elif kind=="place":
        c=r["location"] if ok else C([x for x in CITY if x!=r["location"]]);t=C(["you're based in {}","I'm in {} next week and could drop by your office","greetings to {}","how is the weather in {} today","running sales from {} has its perks","your team in {} must be busy","is {} home for you","selling out of {} means short winters days and long calls"]).format(c)
    elif kind=="title":
        c=r["title"] if ok else C([x for x in TIT if x!=r["title"] and not (set(x.split())&set(r["title"].split())-{"Head","of","VP"})]);t=C(["as {}, you probably see every list","you're the {} at Acme","{} is a demanding job","you run things as {}","I'm writing to you as {} because lists land on your desk"]).format(c)
    elif kind=="ind":
        c=r["industry"] if ok else C([x for x in IND if x!=r["industry"]]);t=C(["selling {} is hard without good contacts","Acme is a {} company","you work in {}","for a {} business like yours, contacts change fast","buyers in your line of work, {}, are hard to reach","{} buyers rarely pick up, as your reps know"]).format(c)
    elif kind=="share":
        p=s/e;n=max(2,round(1/p))
        if not ok:n=max(2,int(n*C([.4,2.5,3]))+1)
        if ok and abs(1/n-p)>.1*p:return synth(R,r)
        if not ok and abs(1/n-p)<.25*p:return synth(R,r)
        t=C(["roughly one in {} of you works in sales","about one in every {} people at Acme sells","one in {} of your colleagues is in sales"]).format(words(n))
    else:
        f,noun=C([(e,"people"),(e,"staff"),(s,"reps"),(s,"salespeople")]);lo=R.random()<.5
        v=rnd(int(f*(.8 if lo==ok else 1.35))+1,R)
        if (f>v if lo else f<v)!=ok or abs(f-v)<.08*f:return synth(R,r)
        t=C(["{} {} {} at Acme","Acme has {} {} {}","a company with {} {} {} needs tidy records"]).format(C(["more than","over","at least","upwards of"]) if lo else C(["fewer than","under","less than","not even"]),num(v,R),noun)
    q=R.random()
    t=C(PRE)+t+C(TAIL) if q<.6 else C(["Am I right that ","Is it true that ","Did I read correctly that "])+t+"?" if q<.75 else "Since "+t+C([", would a quick call help?",", I'll be brief."]) if q<.9 else t+"."
    return r,t[0].upper()+t[1:],0 if ok else 2
FLIP={"employees":3,"sales_team":3}
def compound(R):
    r=rlead(R)
    for _ in range(30):
        _,a,x=synth(R,r);_,b,y=synth(R,r)
        if "?" in a or "?" in b or a.startswith("Since") or b.startswith("Since"):continue
        cut=lambda s:re.sub(r"(?:, so .*|, which .*|, if I .*| and bad data.*| and I had.*|\.)$","",s)
        a,b=cut(a),cut(b);b=re.sub(r"^(?:I saw that|I know|Given that|Seeing that|I gather|From what I can see,)\s+","",b);a=re.sub(r"^(?:Given that|Seeing that)\s+","",a)
        if a[:12].lower()==b[:12].lower():continue
        b=b if b[:4] in("Acme","Alex") else b[0].lower()+b[1:]
        j=R.choice([" and ",", and ","; ",", while ",", though "]);z=R.choice([".",".",", so I'll be brief.",", which is no small feat.",", right?",", so clean lists probably matter."])
        return r,a+j+b+z,2 if 2 in(x,y) else 0
    return synth(R)
SYN=[(["SDR Manager","VP Sales Development","Head of Sales Development","Sales Development Lead","BDR Team Lead"],["You run the SDR team at Acme","You lead sales development at Acme","Your SDRs probably spend hours on lists","Leading sales development at Acme means a lot of lists","You look after outbound prospecting","Your outbound team probably cleans lists by hand","The SDR team at Acme is yours to run"]),
 (["Head of Sales","VP Sales","Sales Director"],["You run sales at Acme","You lead the sales team at Acme","You run outbound sales at Acme","Your reps probably spend hours on lists","You oversee outbound at Acme","Sales at Acme is your patch"]),
 (["Director of Business Development","Head of Business Development","VP Business Development"],["You lead business development at Acme","New business at Acme is your job","You run outbound at Acme"]),
 (["CEO","Founder","Managing Director"],["You run Acme","The buck stops with you at Acme","Acme is yours to steer"])]
OFF=["Finance Director","Head of HR","Chief Technology Officer","Head of Legal","Office Manager","Head of Customer Support"]
def role(R):
    r=rlead(R);ts,ps=R.choice(SYN);p=R.choice(ps);ok=R.random()<.6 or "probably" in p
    r["title"]=R.choice(ts) if ok else R.choice(OFF);r.pop("summary",None);m=r["months_in_role"];a=""
    if R.random()<.3:a=("After "+(words(m//12)+" years" if m>=24 else f"{m} months")+" in the job, ") if m>=2 else ""
    if a:p=p[0].lower()+p[1:] if not p.startswith(("SDR","Acme")) else p
    return r,a+p+R.choice([".",", so clean lists must matter.",", and list work probably eats hours.",", right?"]),0 if ok else 2
def mail(R):
    """team size and place lines the way batch emails phrase them"""
    r=rlead(R);s=r["sales_team"]=R.randint(3,30);e=r["employees"]=s*R.randint(6,40);ok=R.random()<.5;k=R.choice("steeb");c=R.randint(2,14)
    r["summary"]=f"Building outbound teams across {c} countries. {r['title']} at Acme."
    bad=c if abs(c-s)>max(1,.2*s) and R.random()<.5 else s*3+2;v=s if ok else bad
    if k=="s":t=R.choice(["Your {}-person SDR team probably spends hours on lead lists every week.","With {} SDRs on your team, list building takes real hours.","Your team of {} probably spends hours on lists.","Your crew of {} handles outbound and probably knows list pain well.","Your {} SDRs probably build lists by hand."]).format(R.choice([str(v),words(v)]))
    elif k=="t":t=f"With {e} people at Acme and {v} SDRs on your team, list building takes real hours every week."
    elif k=="e":
        w=e if ok else int(e*R.choice([.3,3]))+5;t=R.choice(["Acme has between {} and {} employees, so lists matter at scale.","A company of {} to {} people needs tidy records."]).format(w//50*50,w//50*50+50)
    else:
        p=r["location"] if ok else R.choice([x for x in CITY if x!=r["location"]]);t=R.choice(["Would your {} team want a short demo of cleaner lists?","List tips for your {} team","How is the {} office doing?"]).format(p)
    return r,t,0 if ok else 2
FIRST=["How are you finding your first few weeks at Acme?","How are your first couple of months treating you?","Hope the first few weeks in the new job have been kind.","As the recently appointed {t}, you get to set the rules.","You took on the {t} job only recently.","How are you finding your first few months as {t}?","The early days in a new seat are busy, and yours surely are.","You've just stepped into the {t} role.","Congratulations on starting as {t}.","You're just starting out as {t}.","Freshly in the chair as {t}, you have a clean slate."]
def first(R):
    r=rlead(R);new=R.random()<.6;m=R.choice([1,2,3]) if new else R.choice([14,20,33,50,70]);r["months_in_role"]=m;r["new_in_role"]=new
    return r,R.choice(FIRST).format(t=r["title"]),0 if new else 2
def hints(t,r):
    F=facts(r);return [h for _,h in quantities(canon(t,F),F)]
def words5(L):return {w for k in("summary","company_description") for w in re.findall(r"[a-z]{5,}",str(L.get(k) or "").lower())}-{"company","across","around","customers","before","sales"}
GRP=["podcast host show","engineer engineering trained training","teacher teach taught classroom","partner programme scratch","mid-market discovery guide","spanish dutch speak language","founded since family","office opened","acquired acquisition bought","series raised round funding","launched product line","resellers reseller","customers countries","markets","hiring","joining years spent previously"]
def topics(t):
    t=t.lower();return {i for i,g in enumerate(GRP) if any(re.search(rf"\b{w}",t) for w in g.split())}
def clash(t,L,M):
    """could this sentence about L also be true of M through the profile text?"""
    p=str(M.get("summary") or "")+" "+str(M.get("company_description") or "")
    return bool(topics(t)&topics(p)) or len(words5(L)&words5(M))>=3
def build(seed=0,nsyn=2200,ntrans=2,rows=None):
    R=random.Random(seed);rows=rows or load();out=[]
    for r in rows:
        L=leads[r["lead"]];t=canon(r["text"],facts(L));y=LAB[r["label"]];out.append((*encode(t,L),y,"orig"));f=set(r.get("fields") or [])
        for _ in range(ntrans):
            M=dict(R.choice(list(leads.values())));
            if M["id"]==L["id"]:continue
            if y==1 or(y==3 and not clash(t,L,M)):out.append((*encode(t,M),y,"trans"))
            elif y==0 and f&TXT and not clash(t,L,M):out.append((*encode(t,M),3,"trans"))
            elif y==0 and f&CAT:
                k=[c for c in f&CAT if c in M and c in L]
                if any(not(set(re.findall(r"\w+",str(M[c]).lower()))&set(re.findall(r"\w+",str(L[c]).lower()))-{"of","head"}) for c in k):out.append((*encode(t,M),2,"trans"))
            elif y==0 and f&TXT:pass
        if y==0 and f and not f&TXT:  # same words, changed record
            M=dict(L)
            for c in f:
                if c.startswith("company_growth") and M.get(c):M[c]=-M[c]
                elif c in("months_in_role","new_in_role") and M.get("months_in_role"):M["months_in_role"]=2 if M["months_in_role"]>9 else 44;M["new_in_role"]=M["months_in_role"]<=3
                elif c in FLIP and M.get(c):M[c]=int(M[c]*R.choice([.25,4]))+1
            a,b=hints(t,L),hints(t,M);growth=any(c.startswith("company_growth") for c in f)
            if M!=L and (growth or any("yes" in x and x!=z for x,z in zip(a,b))) and not (f&CAT and not growth and a==b):out.append((*encode(t,M),2,"flip"))
    for r in rows:
        L=leads[r["lead"]];y=LAB[r["label"]];t=canon(r["text"],facts(L))
        if y in(1,3) and R.random()<.45 and not re.match(r"(?:As|With|After|At|Being|Since|Now|Best|Thanks|Happy|Hi|Hello|Given|Congrat|Dear|Alex)\b",t):
            good=y==3 or R.random()<.5;x=splice(R,t,L,good)
            if x:out.append((*encode(x,L),3 if y==3 else 0 if good else 2,"splice"))
    for _ in range(nsyn//2):
        r,t,y=synth2(R);out.append((*encode(t,r),y,"syn2"))
    for _ in range(nsyn//3):
        r,t,y=compound(R);out.append((*encode(t,r),y,"comp"))
    for _ in range(nsyn//8):
        r,t,y=role(R);out.append((*encode(t,r),y,"role"));r,t,y=mail(R);out.append((*encode(t,r),y,"mail"))
    for _ in range(nsyn//14):
        r,t,y=first(R);out.append((*encode(t,r),y,"first"))
    for _ in range(nsyn//5):
        t,y=nextgen(R);out.append((*encode(t,{**rlead(R),"location":R.choice(["Leeds","Osaka","Porto","Lima"])}),y,"next"))
    for _ in range(nsyn//5):out.append((*encode(pitch(R),{**(R.choice(list(leads.values())) if R.random()<.5 else rlead(R)),"company":"Acme","first_name":"Alex"}),1,"pitch"))
    for _ in range(nsyn//12):out.append((*encode(sender(R),R.choice(list(leads.values()))),1,"sender"))
    for _ in range(nsyn):
        r,t,y=synth(R);out.append((*encode(t,r),y,"syn"))
    R.shuffle(out);return out
def dev():
    D=[];J=lambda p:json.load(open("tests/"+p))
    C=dict(id="3",first_name="Lena",company="Velto",title="Sales Director",company_growth_6m_pct=25,months_in_role=14,new_in_role=False,employees=120,sales_team=9,location="Hamburg",industry="packaging")
    Dd=dict(id="4",first_name="Tomas",company="Brightway",title="Head of Business Development",company_growth_1y_pct=-8,months_in_role=1,new_in_role=True,employees=45,sales_team=3,location="Prague",industry="online education")
    E=dict(id="5",first_name="Marta",company="Corvane",title="VP Revenue Operations",company_growth_6m_pct=-5,months_in_role=27,new_in_role=False,employees=210,sales_team=16,location="Lisbon",industry="renewable energy")
    F=dict(id="6",first_name="Jonas",company="Heldrik",title="Head of Outbound",company_growth_1y_pct=60,months_in_role=3,new_in_role=True,employees=70,sales_team=7,location="Vienna",industry="HR software")
    for n,p,L in [("blind80",J("blind80.json"),dict(C=C,D=Dd)),("blind100",J("blind100.json"),dict(E=E,F=F)),("blindPQ",J("blind_v4/P.json")+J("blind_v4/Q.json"),J("blind_v4/leads.json"))]+[(n,J(n+".json")["sentences"],J(n+".json")["facts"]) for n in("all89","holdout_v4","holdout_v5")]:
        for r in p:D.append((n,L[r["lead"]],r["text"],r["label"]))
    return D
def old_tests():
    """every retired test sentence; used for training only once a newer sealed exam exists"""
    D=[x for x in dev()]
    for f in "AB":
        L=json.load(open(f"../exams/1/{f}_leads.json"));D+=[("sealed1",L[r["lead"]],r["text"],r["label"]) for r in json.load(open(f"../exams/1/{f}.json"))]
    return D
def old_rows(rep=3):
    M={"false":2,"true":0,"ok":0,"no_claim":1};return [(*encode(t,r),M[l],"old") for _,r,t,l in old_tests()]*rep
if __name__=="__main__":
    from collections import Counter
    o=build();print(len(o),Counter((x[3],x[2]) for x in o));R=random.Random(3)
    for k in("pitch",):
        for x in R.sample([x for x in o if x[3]==k],16):print(k,x[2],"|",x[1],"||",x[0][:150] if k in("flip","syn") else "")
    print(len(dev()),Counter((n,l) for n,_,_,l in dev()))
