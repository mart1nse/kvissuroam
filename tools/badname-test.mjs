// The racist-slur name filter (worker/badnames.js): names it must catch and innocent ones it must not.
// node tools/badname-test.mjs (no server needed). Add a name here when a player finds a way around it.
import { badName } from '../worker/badnames.js';

const bad = ['nigger', 'NiGgA', 'n1gg3r', 'n i g g e r', 'xXniggaXx', 'Neeger', 'neegrid', 'NEEEGER', 'ниггер', 'негр',
  'Negr', 'Tšurka', 'tsurka', 'tshurka', 'чурка', 'churka', 'хач', 'Khach', 'Xach_Boy', 'жид', 'Zhidovka', 'chernozhopiy',
  'черножопый', 'uzkoglazy', 'katsap', 'кацап', 'chukhna', 'чухонец', 'tibla', 'TIBLA666', 'Pilusilm', 'juudikas',
  'PakiBoy', 'spic', 'Spics', 'chink', 'Chinky', 'gook', 'kike', 'kyke', 'coon', 'wetback', 'towelhead', 'raghead',
  'sandnigger', 'jiggaboo', 'porch monkey', 'Hitler', 'Sieg Heil', 'WhitePower', 'KKK', '1488', 'ryssä', 'hohol',
  'Хохлы', 'moskal', 'pindos', 'nіgger', 'ｎｉｇｇｅｒ', 'Jap', 'yid',
  // swearing (25 Nov)
  'FuckYou', 'fakk', 'ShitLord', 'b1tch', 'cunt', 'Motherfucker', 'Dick', 'perse', 'Sitapea',
  'türapea', 'mongoloid', 'Vuntsonhomo', 'pederast', 'блядь', 'Blyat', 'cyka', 'suka', 'хуй', 'nahui', 'pizdec',
  'пидор', 'mudak', 'gandon', 'долбоёб', 'govno',
  // Finnish (27 Dec)
  'Neekeri', 'n33keri', 'Mutakuono', 'mutiainen', 'Ryssät', 'ryssän', 'nekru', 'Rättipää', 'vinosilmä', 'jutku', 'Vittu', 'V1TTU', 'vitun auto',
  'VitunNopea', 'haista vittu', 'vittuuuu', 'v i t t u', 'paska', 'Paskiainen', 'PaskaKuski', 'paskapää', 'Kusipää', 'kusipaa', 'Mulkku', 'mulkvisti',
  'Runkkari', 'runkku', 'Huora', 'huoranpenikka', 'hintti', 'Hinttari', 'kyrpä', 'Pillu', 'perseennuolija', 'lutka', 'raiskaaja', 'hevonvittu',
  // Latvian (27 Dec)
  'Nēģeris', 'negeris', 'nēģeri', 'nēģers', 'žīds', 'čangalis', 'dirsa', 'Dirsā', 'dirst', 'Pimpis', 'p1mpis', 'pimpja galva', 'Mauka', 'kuce', 'Kuces',
  'peža', 'Pežu', 'pautsitējs', 'izdrāzt', 'atpisies', 'pisies', 'sūds', 'Sūdi', 'Sūdabrālis', 'pidars', 'pidaras', 'nahuj', 'pohuj', 'huj', 'jobans', 'bļaģ, nahuj',
  // vitu at the beginning of a word (28 Dec), and the names seen on the boards
  'vitu', 'Vitu', 'VITU', 'vitu kollane kreem', 'vituwheels', 'VituWheels', 'v1tu', 'v i t u', 'v.i.t.u', 'vituuu', 'witu', '69vitu', 'suur vitu', 'SuurVitu', 'vitupea', 'vitukas', 'vitud',
  'neekeri', 'türaneekeri2', 'NEEKERIT', 'n e e k e r i', 'neek3ri', 'neeeekeri', 'neekerit'];
const good = ['Montenegro', 'Montenegrin', 'Negroni', 'Nigeria', 'Niggle', 'niggardly', 'spicy', 'Raccoon', 'Tycoon',
  'Cocoon', 'Hachiko', 'Hachi', 'Khachapuri', 'Clarissa', 'Japan', 'Japp', 'Moskalenko', 'Gogol', 'mustikas', 'Zhidkiy',
  'дочурка', 'Kuklus', 'Snickers', 'Wogan', 'Dagobert', 'Heebie', 'hats', 'spits', 'antiblack', 'multiblade', 'whittler',
  'winegrower', 'egregious', 'Vinegar', 'stoneground', 'Kolja', 'Vasja', 'VaporHeron', 'V4TYPE-R', '420BHR', 'M1ndFr3ak',
  'Blade', 'обладает', 'слуха', 'Perseus', 'superset', 'hypersonic', 'disperse', 'raiskamine', 'muudaks', 'kapuutsiga', 'kung-fu',
  'põrn', 'äss', 'Kurat', 'su ema', 'Scunthorpe', 'Peacock', 'Dickens', 'Cocktail', 'homogeneous', 'lapidary', 'piebald',
  'eyeball', 'outwatch', 'Cockroach', 'Hitchcock', 'Debiilik', 'Põrka veel rsk', 'Raisk', 'Sussex', 'Pissarro', 'Penistone', 'fakir', 'Fukuoka', 'Assassin', 'Classic',
  // Finnish (27 Dec); perkele and saatana as kurat
  'Perkele', 'Saatana', 'Helvetti', 'Rissanen', 'Ryssälä', 'Paasikivi', 'Virtanen', 'Räikkönen', 'Häkkinen', 'Mutanen', 'Paskala', 'Pilli', 'Hintsa',
  'tupenis', 'negrasos', 'negrust',   'sovittu', 'tarvittu', 'huvittunut', 'ravittu', 'selvitetty', 'maukas', 'kuusipäivä', 'kaapissa', 'esittäjä', 'penisilliini', 'Kulli', 'Vitus', 'Huovinen',
  // vitu inside or at the end of a word, and real names that begin with it (28 Dec)
  'pilvitu', 'Pilvitu', 'PILVITU', 'pilvitu taevas', 'Vitus Bering', 'VitusBering', 'Vitusson', 'Vitucci', 'Vitullo', 'Vituzzo', 'vituperate', 'Vito', 'Vitali', 'A B C', 'V I P',
  // Latvian (27 Dec); velns and bļāviens too
  'Velns', 'Bērziņš', 'Kalniņš', 'Ozoliņš', 'Jānis', 'Krišjānis', 'negribu', 'Negriez', 'pakāpeniski', 'paskats', 'paskaties', 'šļūtene', 'kucēns',
  'sūdzība', 'suds', 'Drazas', 'bļāviens', 'Pistole', 'Kučera', 'Sushi Töölö', 'küsi', 'fuksia'];

const missed = bad.filter((n) => !badName(n)), wrong = good.filter(badName);
console.log(`caught ${bad.length - missed.length}/${bad.length}, innocent wrongly caught ${wrong.length}/${good.length}`);
if (missed.length) console.log('MISSED:', missed.join(', '));
if (wrong.length) console.log('WRONGLY CAUGHT:', wrong.join(', '));
process.exit(missed.length || wrong.length ? 1 : 0);
