const pptxgen = require('pptxgenjs');
const { warnIfSlideHasOverlaps, warnIfSlideElementsOutOfBounds } = require('/home/oai/skills/slides/pptxgenjs_helpers');
const fs = require('fs');
const path = require('path');

const pptx = new pptxgen();
pptx.layout = 'LAYOUT_WIDE';
pptx.author = 'Data Mining Project';
pptx.subject = 'Customers Also Bought Recommendation System';
pptx.title = 'Customers Also Bought';
pptx.company = 'Faculty Project';
pptx.lang = 'sr-Latn-ME';
pptx.theme = {
  headFontFace: 'Aptos Display',
  bodyFontFace: 'Aptos',
  lang: 'sr-Latn-ME'
};
pptx.defineLayout({ name: 'CUSTOM', width: 13.333, height: 7.5 });
pptx.layout = 'CUSTOM';

const C = {
  navy: '12263A',
  blue: '0B7285',
  teal: '14B8A6',
  green: '2F9E44',
  orange: 'F59F00',
  red: 'E03131',
  gray: '495057',
  light: 'F8F9FA',
  line: 'DEE2E6',
  white: 'FFFFFF'
};

function addBg(slide) {
  slide.background = { color: C.white };
  slide.addShape(pptx.ShapeType.rect, { x:0, y:0, w:13.333, h:0.18, fill:{color:C.teal}, line:{color:C.teal} });
}
function title(slide, t, sub='') {
  slide.addText(t, { x:0.65, y:0.45, w:8.8, h:0.45, fontFace:'Aptos Display', fontSize:28, bold:true, color:C.navy, margin:0 });
  if (sub) slide.addText(sub, { x:0.67, y:0.96, w:9.5, h:0.28, fontSize:10.5, color:C.gray, margin:0 });
}
function pill(slide, text, x, y, w, color) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h:0.36, rectRadius:0.08, fill:{color}, line:{color} });
  slide.addText(text, { x:x+0.08, y:y+0.08, w:w-0.16, h:0.18, fontSize:9.5, bold:true, color:C.white, align:'center', margin:0 });
}
function bullet(slide, text, x, y, w, h=0.35) {
  slide.addText('• ' + text, { x, y, w, h, fontSize:15, color:C.gray, margin:0.02, breakLine:false, fit:'shrink' });
}
function kpi(slide, num, label, x, y, w, color) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h:1.0, rectRadius:0.08, fill:{color:'F1F3F5'}, line:{color:'E9ECEF'} });
  slide.addText(num, { x:x+0.15, y:y+0.15, w:w-0.3, h:0.35, fontSize:25, bold:true, color, margin:0, align:'center' });
  slide.addText(label, { x:x+0.15, y:y+0.58, w:w-0.3, h:0.25, fontSize:11, color:C.gray, margin:0, align:'center' });
}
function section(slide, label, x, y, w, color) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h:0.55, rectRadius:0.08, fill:{color}, line:{color} });
  slide.addText(label, { x:x+0.12, y:y+0.16, w:w-0.24, h:0.2, fontSize:12, bold:true, color:C.white, align:'center', margin:0 });
}
function simpleArrow(slide, x1, y1, x2, y2) {
  slide.addShape(pptx.ShapeType.line, { x:x1, y:y1, w:x2-x1, h:y2-y1, line:{color:C.gray, width:1.4, beginArrowType:'none', endArrowType:'triangle'} });
}
function foot(slide, n) {
  slide.addText(`${n}/10`, { x:12.25, y:7.08, w:0.45, h:0.16, fontSize:8.5, color:'ADB5BD', margin:0, align:'right' });
}

// 1
let s = pptx.addSlide(); addBg(s);
s.addText('Customers Also Bought', {x:0.75,y:1.25,w:7.2,h:0.55,fontSize:42,bold:true,color:C.navy,margin:0});
s.addText('Sistem preporuka za online prodavnicu', {x:0.78,y:1.95,w:6.3,h:0.3,fontSize:18,color:C.gray,margin:0});
pill(s,'FP-Growth',0.78,2.55,1.35,C.teal); pill(s,'ALS',2.3,2.55,0.8,C.blue); pill(s,'MMR Diversity',3.28,2.55,1.6,C.orange); pill(s,'Business Margin',5.1,2.55,1.9,C.green);
s.addShape(pptx.ShapeType.arc, {x:8.2,y:1.1,w:3.25,h:3.25,line:{color:C.teal,width:4},adjustPoint:0.25});
s.addText('🛒', {x:8.85,y:1.6,w:1.6,h:1.0,fontSize:56,margin:0,align:'center'});
s.addText('Real-time preporuke za povećanje vrijednosti korpe', {x:7.6,y:4.7,w:4.8,h:0.3,fontSize:17,bold:true,color:C.navy,align:'center',margin:0});
s.addText('Data Mining završni projekat', {x:0.78,y:6.55,w:3.4,h:0.25,fontSize:12,color:C.gray,margin:0}); foot(s,1);

// 2
s = pptx.addSlide(); addBg(s); title(s,'Problem i poslovni cilj','Online prodavnica trenutno nema pametne sugestije dodatnih proizvoda.');
section(s,'Kupac ima korpu',0.9,2.1,2.15,C.blue); simpleArrow(s,3.2,2.37,4.05,2.37);
section(s,'Engine analizira obrasce',4.25,2.1,2.55,C.teal); simpleArrow(s,7.0,2.37,7.85,2.37);
section(s,'Preporuka',8.05,2.1,1.85,C.green); simpleArrow(s,10.1,2.37,10.95,2.37);
section(s,'Veća korpa',11.15,2.1,1.35,C.orange);
bullet(s,'Prepoznati proizvode koji se često kupuju zajedno.',1.05,4.05,5.2);
bullet(s,'Prikazati samo preporuke sa realnom poslovnom vrijednošću.',1.05,4.55,5.8);
bullet(s,'Objasniti preporuku tako da bude razumljiva korisniku i profesoru.',1.05,5.05,6.7);
kpi(s,'+ AOV','cilj: veća vrijednost korpe',8.35,4.25,2.0,C.green);
kpi(s,'UX','real-time sugestije',10.65,4.25,1.9,C.teal); foot(s,2);

// 3
s = pptx.addSlide(); addBg(s); title(s,'Podaci','Projekat podržava pravi Instacart dataset, a ZIP već ima demo Instacart-like podatke.');
kpi(s,'450','demo narudžbi',0.9,1.7,2.0,C.blue); kpi(s,'51','proizvod',3.2,1.7,1.85,C.teal); kpi(s,'5.38','prosječna korpa',5.35,1.7,2.15,C.green); kpi(s,'500','pravila',7.8,1.7,1.75,C.orange); kpi(s,'510','ALS parova',9.85,1.7,1.9,C.red);
bullet(s,'Realni fajlovi: products.csv, order_products__prior.csv i opciono departments.csv.',1.0,4.0,8.7);
bullet(s,'Ako fajlovi nisu prisutni, sistem automatski koristi reproducibilan demo dataset.',1.0,4.5,8.9);
bullet(s,'Demo podaci imaju kupovne misije: doručak, pasta, proteinski obrok, snack i slično.',1.0,5.0,8.8);
s.addText('Ovo omogućava da aplikacija radi odmah u VS Code-u, a zatim se lako prebaci na pravi Instacart.', {x:1.0,y:6.0,w:10.6,h:0.3,fontSize:15,bold:true,color:C.navy,margin:0}); foot(s,3);

// 4
s = pptx.addSlide(); addBg(s); title(s,'Metodologija','Pipeline pokriva kompletan tok: podaci → modeli → web aplikacija.');
const steps = [['1. Podaci','Instacart / demo'],['2. FP-Growth','support, confidence, lift'],['3. ALS','latentni faktori'],['4. Business score','marža proizvoda'],['5. MMR','raznovrsnost'],['6. Streamlit','demo aplikacija']];
let x=0.7; for (let i=0;i<steps.length;i++){ section(s,steps[i][0],x,2.0,1.75,[C.blue,C.teal,C.green,C.orange,C.red,C.navy][i]); s.addText(steps[i][1],{x:x,y:2.7,w:1.75,h:0.4,fontSize:10.5,color:C.gray,align:'center',margin:0}); if(i<steps.length-1) simpleArrow(s,x+1.82,2.27,x+2.25,2.27); x+=2.05; }
bullet(s,'FP-Growth daje objašnjiva pravila “ako kupuješ X, preporuči Y”.',1.0,4.3,8.8);
bullet(s,'ALS hvata obrasce koji nisu direktno vidljivi u jednom pravilu.',1.0,4.8,8.2);
bullet(s,'Finalni ranking spaja ML kvalitet i poslovnu vrijednost.',1.0,5.3,8.2); foot(s,4);

// 5
s = pptx.addSlide(); addBg(s); title(s,'FP-Growth pravila','Metrike odlučuju koja pravila imaju smisla.');
s.addText('Antecedent', {x:0.95,y:1.85,w:2.0,h:0.3,fontSize:18,bold:true,color:C.blue,align:'center',margin:0});
s.addText('→', {x:3.05,y:1.8,w:0.5,h:0.3,fontSize:24,bold:true,color:C.gray,align:'center',margin:0});
s.addText('Consequent', {x:3.75,y:1.85,w:2.0,h:0.3,fontSize:18,bold:true,color:C.green,align:'center',margin:0});
s.addText('Banana + Greek Yogurt', {x:0.7,y:2.55,w:2.5,h:0.35,fontSize:15,color:C.gray,align:'center',margin:0});
s.addText('Granola', {x:3.75,y:2.55,w:1.9,h:0.35,fontSize:15,color:C.gray,align:'center',margin:0});
kpi(s,'support','koliko često se javlja pravilo',6.8,1.65,2.0,C.blue); kpi(s,'confidence','vjerovatnoća kupovine Z',9.0,1.65,2.1,C.teal); kpi(s,'lift','koliko je pravilo korisno',8.0,3.4,2.2,C.orange);
bullet(s,'Pravila sa niskim liftom se filtriraju kao besmislena.',0.95,4.75,6.2);
bullet(s,'Pravila sa visokom confidence i lift-om ulaze u finalni ranking.',0.95,5.25,6.9);
bullet(s,'Aplikacija prikazuje i tabelu pravila i network graph.',0.95,5.75,6.2); foot(s,5);

// 6
s = pptx.addSlide(); addBg(s); title(s,'ALS collaborative filtering','Drugi model uči latentne sličnosti proizvoda iz istorije korpi.');
section(s,'User / korpa matrica',1.0,1.8,2.4,C.blue); simpleArrow(s,3.65,2.07,4.45,2.07);
section(s,'ALS faktorizacija',4.65,1.8,2.35,C.teal); simpleArrow(s,7.25,2.07,8.05,2.07);
section(s,'Item similarity',8.25,1.8,2.2,C.green);
s.addText('ALS dopunjava FP-Growth: ako pravilo nije direktno pronađeno, model i dalje može preporučiti proizvod na osnovu sličnih korpi.', {x:1.0,y:3.55,w:9.7,h:0.6,fontSize:17,bold:true,color:C.navy,margin:0});
bullet(s,'Implicit feedback: proizvod je kupljen ili nije kupljen.',1.0,4.75,7.0);
bullet(s,'Latentni faktori pretvaraju proizvode u vektore.',1.0,5.25,7.0);
bullet(s,'Top slični proizvodi se spajaju sa FP-Growth preporukama.',1.0,5.75,7.5); foot(s,6);

// 7
s = pptx.addSlide(); addBg(s); title(s,'Business filter i MMR diversity','Preporuka ne treba biti samo statistički tačna, već i poslovno korisna.');
section(s,'ML skor',0.95,1.85,1.8,C.blue); simpleArrow(s,2.95,2.12,3.55,2.12);
section(s,'Marža',3.75,1.85,1.6,C.green); simpleArrow(s,5.55,2.12,6.15,2.12);
section(s,'Lift filter',6.35,1.85,1.7,C.orange); simpleArrow(s,8.25,2.12,8.85,2.12);
section(s,'MMR',9.05,1.85,1.5,C.red); simpleArrow(s,10.75,2.12,11.35,2.12);
section(s,'Final rank',11.55,1.85,1.25,C.navy);
bullet(s,'Marža simulira poslovni prioritet: preporučiti proizvode koji donose vrijednost.',1.0,4.1,9.5);
bullet(s,'MMR kažnjava previše slične preporuke, npr. 5 vrsta istog jogurta.',1.0,4.65,9.2);
bullet(s,'Korisnik dobija miks relevantnih i raznovrsnih proizvoda.',1.0,5.2,8.1); foot(s,7);

// 8
s = pptx.addSlide(); addBg(s); title(s,'Web aplikacija','Streamlit dashboard za live demo na odbrani.');
s.addShape(pptx.ShapeType.roundRect,{x:0.95,y:1.55,w:5.05,h:4.9,rectRadius:0.08,fill:{color:'F8F9FA'},line:{color:'DEE2E6'}});
s.addText('Korpa kupca', {x:1.25,y:1.9,w:2.0,h:0.25,fontSize:16,bold:true,color:C.navy,margin:0});
pill(s,'Banana',1.25,2.45,1.0,C.orange); pill(s,'Greek Yogurt',2.45,2.45,1.65,C.blue);
s.addText('Get Recommendations', {x:1.25,y:3.3,w:2.3,h:0.32,fontSize:14,bold:true,color:C.white,align:'center',margin:0,fill:{color:C.teal}});
s.addShape(pptx.ShapeType.roundRect,{x:6.65,y:1.55,w:5.55,h:4.9,rectRadius:0.08,fill:{color:'F8F9FA'},line:{color:'DEE2E6'}});
s.addText('Preporuke', {x:7.0,y:1.9,w:1.6,h:0.25,fontSize:16,bold:true,color:C.navy,margin:0});
['Granola  •  lift 2.41','Honey  •  lift 1.96','Oats  •  ALS 0.84','Blueberries  •  ALS 0.77'].forEach((t,i)=>{ s.addText(t,{x:7.0,y:2.45+i*0.55,w:3.5,h:0.25,fontSize:14,color:C.gray,margin:0}); });
bullet(s,'Multiselect unos proizvoda.',1.0,6.75,3.2,0.22);
bullet(s,'Tabela preporuka, grafici i objašnjenja.',4.2,6.75,4.3,0.22);
bullet(s,'Network graph pravila.',8.65,6.75,3.0,0.22); foot(s,8);

// 9
s = pptx.addSlide(); addBg(s); title(s,'Rezultati i evaluacija','Model se vrednuje kroz jačinu pravila, pokrivenost i kvalitet preporuke.');
kpi(s,'9.77','najveći lift',1.0,1.75,2.0,C.orange); kpi(s,'91.7%','najveća confidence',3.35,1.75,2.3,C.green); kpi(s,'500','pravila poslije filtera',6.0,1.75,2.2,C.blue); kpi(s,'8','top preporuka',8.6,1.75,1.9,C.teal);
bullet(s,'Baseline: preporučivanje najpopularnijih proizvoda.',1.0,4.2,6.8);
bullet(s,'Poboljšanje: personalizovana korpa kroz pravila i ALS.',1.0,4.7,7.2);
bullet(s,'Dodatna vrijednost: objašnjivost, marža i diversity filter.',1.0,5.2,7.5);
bullet(s,'Demo rezultat izgleda kao “Customers also bought” komponenta online shopa.',1.0,5.7,8.8); foot(s,9);

// 10
s = pptx.addSlide(); addBg(s); title(s,'Zaključak i live demo','Projekat ispunjava tehnički, ML i UX dio zadatka.');
bullet(s,'Funkcionalan end-to-end pipeline: podaci, trening, modeli, aplikacija.',1.0,1.8,9.5);
bullet(s,'Hybrid pristup: FP-Growth + ALS collaborative filtering.',1.0,2.35,8.3);
bullet(s,'Business filter: marža + lift + confidence + MMR diversity.',1.0,2.9,8.8);
bullet(s,'Streamlit aplikacija spremna za live demo.',1.0,3.45,7.2);
s.addText('Komanda za demo:', {x:1.0,y:4.6,w:2.0,h:0.25,fontSize:16,bold:true,color:C.navy,margin:0});
s.addText('streamlit run app.py', {x:1.0,y:5.1,w:4.0,h:0.35,fontSize:18,bold:true,color:C.teal,margin:0});
s.addText('Hvala na pažnji!', {x:7.2,y:4.65,w:4.2,h:0.55,fontSize:34,bold:true,color:C.navy,align:'center',margin:0}); foot(s,10);

for (const slide of pptx._slides) {
  warnIfSlideHasOverlaps(slide, pptx, { muteContainment: true, ignoreDecorativeShapes: true });
  warnIfSlideElementsOutOfBounds(slide, pptx);
}

pptx.writeFile({ fileName: path.join(__dirname, 'data_mining_recommender_presentation.pptx') });
