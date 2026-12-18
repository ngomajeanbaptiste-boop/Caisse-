# Fabrique demo/index.html (catalogue de boissons, prix fictifs) à partir de index.html.
# Usage : python3 tools/make_demo.py   (depuis la racine du dépôt)
import re, math, json
s = open('index.html').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)

# 1) Isolement complet de la vraie appli (stockage, photos, hors-ligne)
rep("const KEY='caisse-epicerie-v1';", "const KEY='caisse-demo-v3';")
rep("const DEMO=false;", "const DEMO=true;")
rep("indexedDB.open('caisse-docs',1)", "indexedDB.open('caisse-demo-docs',1)")
rep('<link rel="manifest" href="manifest.webmanifest">\n', '')
s = re.sub(r"if\('serviceWorker' in navigator&&[^\n]*\n", "", s); assert 'serviceWorker.register' not in s
s = s.replace('href="icon-192.png"', 'href="../icon-192.png"').replace('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"')
rep("<title>Caisse Épicerie</title>", "<title>Caisse Épicerie – Démo</title>")
s = re.sub(r"const APP_VERSION='([^']*)';", lambda m: f"const APP_VERSION='{m.group(1)} · Démo';", s, count=1)

# 2) Catalogue de boissons : tous les prix sont FICTIFS.
CASIERS = [['"33" Export 33 cl','Bières'],['"33" Export 65 cl','Bières'],['Beaufort 50 cl','Bières'],['Booster 30 cl','Alcools'],['Castel 50 cl','Bières'],['Chill 33 cl','Bières'],['Chill 50 cl','Bières'],['Doppel Munich 33 cl','Bières'],['Doppel Munich 65 cl','Bières'],['Guinness 33 cl','Bières'],['Guinness 65 cl','Bières'],['Jus 30 cl','Sucreries'],['Jus 60 cl','Sucreries'],['Regab 33 cl','Bières'],['Regab 65 cl','Bières'],['Sombreros 33 cl','Bières'],['Sombreros 50 cl','Bières'],['Sumol 60 cl','Sucreries'],['Vino Cola 33 cl','Sucreries'],['Flag 50 cl','Bières']]
bpc = lambda n: 12 if re.search('65|60', n) else 20 if '50' in n else 24
cat = []
for i, (n, c) in enumerate(CASIERS):
    b = bpc(n); pc = 6000 + (i * 7 % 9) * 500; pa = round(pc / b); pv = math.ceil(pa * 1.3 / 50) * 50
    cat.append(dict(nom=n, cat=c, pa=pa, pv=pv, colis=b, unite='bouteille', seuil=b // 2))
EAUX = [  # nom, prix d'achat unitaire indicatif, prix de vente indicatif, unités par pack, unité
    ('Andza 1,5 L', 350, 450, 6, 'bouteille'), ('Andza 0,5 L', 200, 300, 12, 'bouteille'), ('Andza Citron 1,5 L', 400, 550, 6, 'bouteille'),
    ('Abora 1,5 L', 300, 400, 6, 'bouteille'), ('Akewa 5 L', 1100, 1500, 1, 'bidon'), ('Akewa 10 L', 1800, 2300, 1, 'bidon')]
for n, pa, pv, k, u in EAUX:
    cat.append(dict(nom=n, cat='Eaux', pa=pa, pv=pv, colis=k, unite=u, seuil=max(k, 4)))

demo_js = r"""
const CATALOGUE=%s;
const CATS_DEMO=['Bières','Sucreries','Alcools','Eaux'];
function addCatalogue(date,avecStock){CATALOGUE.forEach((c,i)=>addProduit({nom:c.nom,code:'602'+String(1001+i).padStart(10,'0'),cat:c.cat,pa:c.pa,pv:c.pv,unite:c.unite,seuil:c.seuil,stock:avecStock?Math.max(c.colis*4,12):0},date))}
function seed(){db=blank();db.exemple=true;const P=db.params;P.catsProd=[...CATS_DEMO];
  Object.assign(P,{nom:'Épicerie Démo',adresse:'Libreville',tel:'',msg:'Merci de votre visite ! (démonstration)',apports:{'Espèces':150000,'Airtel Money':50000,'Moov Money':20000}});
  let s=11;const rnd=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
  const at=(dAgo,h,m=0)=>{const d=new Date();d.setDate(d.getDate()-dAgo);d.setHours(h,m,0,0);return d.toISOString()};
  const fr=[{id:uid(),nom:'Distributeur de boissons',tel:'',adresse:'Libreville'}];db.fournisseurs=fr;
  db.clients=[['Maman Pauline','',30000],['M. Ondo','',20000],['Tonton Moussa','',15000]].map(([nom,tel,plafond])=>({id:uid(),nom,tel,plafond}));
  addCatalogue(at(30,7),true);const ps=db.produits;const byN=n=>ps.find(p=>p.nom.startsWith(n));
  const colis=(n,k)=>{const p=byN(n),c=CATALOGUE.find(x=>x.nom===p.nom);return{pid:p.id,q:c.colis*k,pu:p.pa}};
  const now=new Date();
  for(let d=29;d>=0;d--){
    if(d===25)db.depenses.push({id:uid(),date:at(d,9),cat:'Loyer',lib:'Loyer du local',montant:75000,mode:'Espèces'});
    if(d===21)enregistrerAchat({fid:fr[0].id,ref:'FA-1185',paye:150000,mode:'Espèces',lignes:[colis('Regab 65',6),colis('Regab 33',3),colis('"33" Export 65',3),colis('Castel 50',3),colis('Guinness 33',2),colis('Beaufort 50',2),colis('Vino Cola',2),colis('Jus 60',2),colis('Andza 1,5',10),colis('Andza 0,5',4),colis('Akewa 10',6)]},at(d,10));
    if(d===18)db.depenses.push({id:uid(),date:at(d,10),cat:'Électricité & eau',lib:'Facture électricité (réfrigérateurs)',montant:42000,mode:'Airtel Money'});
    if(d===10){enregistrerAchat({fid:fr[0].id,ref:'FA-1207',paye:0,mode:'Espèces',lignes:[colis('Regab 65',5),colis('Doppel Munich 65',2),colis('Flag 50',2),colis('Booster',2),colis('Sumol',2),colis('Chill 33',2),colis('Andza 1,5',8),colis('Abora',4),colis('Akewa 5',6)]},at(d,9));
      db.depenses.push({id:uid(),date:at(d,9,30),cat:'Transport',lib:'Transport des casiers',montant:5000,mode:'Espèces'})}
    if(d===6)db.paiements.push({id:uid(),date:at(d,11),fid:fr[0].id,montant:80000,mode:'Airtel Money'});
    if(d===4){const p=byN('Regab 65');if(p.stock>=2)ajusterStock(p.id,-2,'perte','2 bouteilles cassées',at(d,15))}
    if(d===3)db.depenses.push({id:uid(),date:at(d,18),cat:'Salaires',lib:'Avance vendeur',montant:40000,mode:'Espèces'});
    if(d===2)db.reglements.push({id:uid(),date:at(d,17),cid:db.clients[0].id,montant:5000,mode:'Moov Money'});
    if(d<21){const n=d===0?Math.max(3,Math.min(9,now.getHours()-7)):14+Math.floor(rnd()*8);
      for(let k=0;k<n;k++){const h=8+Math.floor((k/n)*13),mi=Math.floor(rnd()*59);let date=at(d,h,mi);if(d===0&&new Date(date)>now)date=new Date(now-((n-k)*9*60000)).toISOString();
        const nl=1+Math.floor(rnd()*3),lines=[];for(let j=0;j<nl;j++){const p=ps[Math.floor(rnd()*ps.length)];const q=p.pv<1000?1+Math.floor(rnd()*5):1;
          if(p.stock-q>=4&&!lines.some(l=>l.pid===p.id))lines.push({pid:p.id,q})}
        if(!lines.length)continue;const x=rnd();let mode=x<.6?'Espèces':x<.83?'Airtel Money':x<.92?'Moov Money':'Crédit';const client=mode==='Crédit'?db.clients[Math.floor(rnd()*3)].id:'';
        const v=enregistrerVente({lignes:lines,remise:0,mode,client,recu:null},date);if(mode==='Espèces'&&rnd()<.5){const t=v.total;v.recu=[1000,2000,5000,10000].find(b=>b>=t)||t}}}
  }
  db.mouvements.sort((a,b)=>a.date.localeCompare(b.date));db.ventes.sort((a,b)=>a.date.localeCompare(b.date));db.ventes.forEach((v,i)=>v.num=i+1);db.seq=db.ventes.length+1;
  return db}
""" % json.dumps(cat, ensure_ascii=False)
i = s.index('function seed(){'); j = s.index('/* ========== Application installable')
s = s[:i] + demo_js.strip() + '\n\n' + s[j:]

# 3) « Démarrer à vide » garde le catalogue, sans stock ni opérations
rep("db=blank();docClear();if(!ex)db.params=P;db.params.apports={'Espèces':0,'Airtel Money':0,'Moov Money':0};",
    "db=blank();docClear();if(!ex)db.params=P;else{db.params.nom='Mon commerce';db.params.catsProd=[...CATS_DEMO]}db.params.apports={'Espèces':0,'Airtel Money':0,'Moov Money':0};addCatalogue(new Date().toISOString(),false);")
rep("commit('Données effacées. Renseignez votre boutique puis créez vos produits.')",
    "commit('Démo remise à zéro : le catalogue de boissons est conservé. Renseignez votre commerce, puis réceptionnez vos premiers casiers.')")
rep("'Effacer tous les produits, ventes, clients, fournisseurs et dépenses ? Les paramètres de la boutique sont conservés. Pensez à télécharger ou copier une sauvegarde avant.'",
    "'Remettre la démo à zéro ? Les ventes, achats, clients et stocks sont effacés. Le catalogue de boissons est conservé, avec un stock à zéro.'")
rep("<b>Données d'exemple.</b> Explorez librement, puis démarrez votre vraie caisse à vide.",
    "<b>Version de démonstration.</b> Catalogue de boissons déjà chargé : vendez, recevez des casiers, fermez la caisse, consultez le journal et la balance. Prix fictifs. Remise à zéro tous les 7 jours.")
# 4) Première ouverture, ou plus de 7 jours : données fictives neuves
rep("db=load()||blank();\n", "db=load();if(!db||Date.now()-(+localStorage.getItem('caisse_demo_debut')||0)>7*864e5){docClear();seed();save();try{localStorage.setItem('caisse_demo_debut',Date.now())}catch(e){}}\n")
open('demo/index.html', 'w').write(s)
print('demo/index.html :', len(cat), 'produits')
