"""Reproduce all synthetic datasets, relational database and validated dashboard aggregates.
Run: python build_data.py (Python 3.10+, standard library only).
"""
from pathlib import Path
import csv, sqlite3, random, calendar, json
from datetime import date, timedelta

ROOT=Path(__file__).resolve().parent
R=random.Random(20261228)
REGIONS=['South','West','North','East']
CATEGORIES=['Cutting Tools','Safety Equipment','Machine Components','Precision Instruments']
BRANCHES=['Branch A','Branch B','Branch C','Branch D']
CHANNELS=['Digital','Referral','Walk-in','School outreach']
COURSES=['Foundation','Engineering Entrance','Medical Entrance']
def write_csv(name, header, data):
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(header); w.writerows(data)
def month_days(y,m):
    return calendar.monthrange(y,m)[1]
products=[]
for i in range(1,25):
    cat=CATEGORIES[(i-1)%4]; base=R.randint(450,3800)
    products.append((i,f'Product {i:02d}',cat,base,round(base*R.uniform(.50,.72),2)))
customers=[(i,f'Account {i:03d}',REGIONS[(i-1)%4],R.choice(['SME','Enterprise','Distributor'])) for i in range(1,101)]
orders=[]; targets=[]; leads=[]
for y in [2024,2025]:
    for m in range(1,13):
        ym=f'{y}-{m:02d}'
        for reg_ix,reg in enumerate(REGIONS):
            targets.append((ym,reg, [385000,340000,320000,285000][reg_ix]*(1+(y-2024)*.10)*(1+.04*(m in [3,6,9,12]))))
            regional_customers=[c for c in customers if c[2]==reg]
            for k in range(R.randint(35,65)+(y-2024)*8):
                p=R.choice(products); c=R.choice(regional_customers)
                dt=date(y,m,R.randint(1,month_days(y,m)))
                q=R.randint(1,9); price=round(p[3]*R.uniform(.9,1.13),2)
                status=R.choices(['Delivered','Open','Cancelled'],[.88,.07,.05])[0]
                due=dt+timedelta(days=R.randint(3,9))
                delivered=due+timedelta(days=R.choices([-2,-1,0,1,2,3,4],[12,20,38,12,9,6,3])[0]) if status=='Delivered' else None
                orders.append((len(orders)+1,dt.isoformat(),c[0],p[0],q,price,p[4],status,due.isoformat(),delivered.isoformat() if delivered else ''))
        for bi,branch in enumerate(BRANCHES):
            for k in range(R.randint(45,90)+(y-2024)*12):
                channel=R.choices(CHANNELS,[.40,.24,.22,.14])[0]; course=R.choice(COURSES)
                dt=date(y,m,R.randint(1,month_days(y,m)))
                contacted=R.random()<.88; counselled=contacted and R.random()<.76
                conversion={'Digital':.39,'Referral':.58,'Walk-in':.53,'School outreach':.36}[channel] - bi*.025
                admitted=counselled and R.random()<conversion
                enrolled=dt+timedelta(days=R.randint(1,16)) if admitted else None
                fee={'Foundation':35000,'Engineering Entrance':85000,'Medical Entrance':110000}[course] if admitted else 0
                collected=round(fee*R.choices([.25,.50,.75,1],[.14,.30,.20,.36])[0],2) if admitted else 0
                leads.append((len(leads)+1,dt.isoformat(),branch,channel,course,int(contacted),int(counselled),int(admitted),enrolled.isoformat() if admitted else '',fee,collected))
targets=[(m,r,round(v,2)) for m,r,v in targets]

datasets={
'products.csv':(['product_id','product_name','category','list_price','unit_cost'],products),
'customers.csv':(['customer_id','account_name','region','segment'],customers),
'sales_orders.csv':(['order_id','order_date','customer_id','product_id','quantity','unit_price','unit_cost','status','due_date','delivered_date'],orders),
'monthly_targets.csv':(['month','region','revenue_target'],targets),
'admissions.csv':(['lead_id','lead_date','branch','channel','course','contacted','counselled','admitted','enrolled_date','tuition','fee_collected'],leads)}
for file,(header,rows) in datasets.items(): write_csv(file,header,rows)
db=ROOT/'analytics.sqlite'
if db.exists(): db.unlink()
con=sqlite3.connect(db); con.execute('PRAGMA foreign_keys=ON')
con.executescript("""
CREATE TABLE products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, category TEXT NOT NULL, list_price REAL CHECK(list_price>0), unit_cost REAL CHECK(unit_cost>0));
CREATE TABLE customers(customer_id INTEGER PRIMARY KEY, account_name TEXT NOT NULL, region TEXT NOT NULL, segment TEXT NOT NULL);
CREATE TABLE sales_orders(order_id INTEGER PRIMARY KEY, order_date TEXT NOT NULL, customer_id INTEGER REFERENCES customers, product_id INTEGER REFERENCES products, quantity INTEGER CHECK(quantity>0), unit_price REAL CHECK(unit_price>0), unit_cost REAL CHECK(unit_cost>0), status TEXT CHECK(status IN ('Delivered','Open','Cancelled')), due_date TEXT NOT NULL, delivered_date TEXT, CHECK((status='Delivered')=(delivered_date IS NOT NULL AND delivered_date!='')));
CREATE TABLE monthly_targets(month TEXT, region TEXT, revenue_target REAL CHECK(revenue_target>0), PRIMARY KEY(month,region));
CREATE TABLE admissions(lead_id INTEGER PRIMARY KEY, lead_date TEXT NOT NULL, branch TEXT, channel TEXT, course TEXT, contacted INTEGER CHECK(contacted IN (0,1)), counselled INTEGER CHECK(counselled IN (0,1)), admitted INTEGER CHECK(admitted IN (0,1)), enrolled_date TEXT, tuition REAL CHECK(tuition>=0), fee_collected REAL CHECK(fee_collected>=0 AND fee_collected<=tuition), CHECK(admitted<=counselled AND counselled<=contacted));
CREATE INDEX idx_orders_date ON sales_orders(order_date);
CREATE INDEX idx_leads_date ON admissions(lead_date);
CREATE VIEW sales_detail AS
SELECT o.*, c.region, c.segment, p.category, p.product_name,
CASE WHEN o.status='Delivered' THEN o.quantity*o.unit_price ELSE 0 END AS revenue,
CASE WHEN o.status='Delivered' THEN o.quantity*(o.unit_price-o.unit_cost) ELSE 0 END AS gross_profit,
CASE WHEN o.status='Delivered' AND o.delivered_date<=o.due_date THEN 1 ELSE 0 END AS on_time
FROM sales_orders o JOIN customers c USING(customer_id) JOIN products p USING(product_id);
""")
for name,(header,rows) in datasets.items():
    table=name[:-4]; con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in header)})",rows)
con.commit()
assert not con.execute('PRAGMA foreign_key_check').fetchall()
assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
assert con.execute('SELECT count(*) FROM admissions WHERE admitted>counselled OR counselled>contacted OR fee_collected>tuition').fetchone()[0]==0

def run_named_sql(file):
    text=(ROOT/file).read_text()
    # Each named query is explicitly marked; one select statement per block.
    parts=text.split('-- QUERY: ')[1:]
    results={}
    for block in parts:
        name,sql=block.split('\n',1)
        cur=con.execute(sql.strip())
        cols=[c[0] for c in cur.description]
        results[name]=[dict(zip(cols,row)) for row in cur.fetchall()]
        print(f'{file}: {name} — {len(results[name])} rows')
    return results
results={'sales':run_named_sql('sales_analysis.sql'),'education':run_named_sql('admissions_analysis.sql')}
(ROOT/'query_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
def dict_rows(sql):
    cur=con.execute(sql)
    return [dict(zip([d[0] for d in cur.description],row)) for row in cur.fetchall()]
dashboard={
'monthly':dict_rows("""
SELECT t.month,t.region,ROUND(COALESCE(SUM(s.revenue),0),2) revenue,
ROUND(COALESCE(SUM(s.gross_profit),0),2) profit,t.revenue_target target,
COUNT(CASE WHEN s.status='Delivered' THEN 1 END) delivered,
COALESCE(SUM(s.on_time),0) on_time
FROM monthly_targets t LEFT JOIN sales_detail s ON substr(s.order_date,1,7)=t.month AND s.region=t.region
GROUP BY t.month,t.region,t.revenue_target ORDER BY t.month,t.region
"""),
'categories':dict_rows("""
SELECT substr(order_date,1,4) year,region,category,ROUND(SUM(revenue),2) revenue,ROUND(SUM(gross_profit),2) profit
FROM sales_detail GROUP BY 1,2,3 ORDER BY 1,2,3
"""),
'admissions':dict_rows("""
SELECT substr(lead_date,1,4) year,branch,channel,COUNT(*) leads,SUM(contacted) contacted,
SUM(counselled) counselled,SUM(admitted) admitted,ROUND(SUM(tuition),2) tuition,ROUND(SUM(fee_collected),2) collected
FROM admissions GROUP BY 1,2,3 ORDER BY 1,2,3
""")}
payload=json.dumps(dashboard,separators=(',',':')).replace('</','<\\/')
template=(ROOT/'dashboard_template.html').read_text()
(ROOT/'dashboard.html').write_text(template.replace('__DATA_JSON__',payload),encoding='utf-8')
con.close()
print(f'Validated {len(orders):,} synthetic orders and {len(leads):,} synthetic leads.')
