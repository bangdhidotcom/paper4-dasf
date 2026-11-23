import json
for p in ('DBR','DASF'):
    m=json.load(open(f'/tmp/audit_{p}.json'))['metrics']
    d=m['dataTx']*160*8/100/1000
    c=m['ctrlTx']*60*8/100/1000
    print(p, 'dataTx',m['dataTx'],'ctrlTx',m['ctrlTx'],'PDR',round(m['pdr']*100,1),
          'offered_kbps',round(d+c,1),'data_kbps',round(d,1),'ctrl_kbps',round(c,1))
