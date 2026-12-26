"""The carols: tunes, words and chords, typed in by hand. Every tune is traditional or by somebody who died well over 70 years ago, and all the
words were in print before 1929. The arrangements (make_songs.py) are our own.
  mel    notes as pitch:beats, bar lines are only there to check the sums
  words  one syllable per note: a trailing - joins it to the next, _ holds the last one on; / starts a new line on the screen
  ch     chords as name:beats
  secs   what happens: which verse, how far up it's moved, how big the band is (1 to 4)"""
S = {}
S['wen'] = dict(t='Good King Wenceslas', by='Tune 1582, words J. M. Neale 1853', hard=1, bpm=132, beats=4, style='march', pick=0, mel='''
G4:1 G4:1 G4:1 A4:1 | G4:1 G4:1 D4:2 | E4:1 D4:1 E4:1 F#4:1 | G4:2 G4:2 | G4:1 G4:1 G4:1 A4:1 | G4:1 G4:1 D4:2 | E4:1 D4:1 E4:1 F#4:1 | G4:2 G4:2 |
D5:1 C5:1 B4:1 A4:1 | B4:1 A4:1 G4:2 | E4:1 D4:1 E4:1 F#4:1 | G4:2 G4:2 | D4:1 D4:1 E4:1 F#4:1 | G4:1 G4:1 A4:2 | D5:1 C5:1 B4:1 A4:1 | G4:2 C5:2 | G4:4''',
 ch='G:4 | G:4 | C:1 G:1 Am:1 D:1 | G:4 | G:4 | G:4 | C:1 G:1 Am:1 D:1 | G:4 | G:1 D7:1 G:1 D:1 | G:1 D:1 Em:2 | C:1 G:1 Am:1 D:1 | G:4 | G:2 C:1 D:1 | Em:2 D:2 | G:1 D7:1 G:1 D:1 | Em:2 C:2 | G:4',
 words=['''Good King Wen- ces- las looked out / On the feast of Ste- phen, / When the snow lay round a- bout, / Deep and crisp and e- ven. /
Bright- ly shone the moon that night, / Though the frost was cru- el, / When a poor man came in sight, / Gath- 'ring win- ter fu- _ el.''',
 '''Hith- er, page, and stand by me, / If thou know'st it, tell- ing, / Yon- der pea- sant, who is he? / Where and what his dwell- ing? /
Sire, he lives a good league hence, / Un- der- neath the moun- tain, / Right a- gainst the for- est fence, / By Saint Ag- nes' foun- _ tain.'''],
 secs=[(0, 0, 2), (1, 0, 4)])
S['jin'] = dict(t='Jingle Bells', by='James Pierpont, 1857', hard=2, bpm=186, beats=4, style='stride', pick=0, mel=['''
C4:1 A4:1 G4:1 F4:1 | C4:3 C4:.5 C4:.5 | C4:1 A4:1 G4:1 F4:1 | D4:4 | D4:1 Bb4:1 A4:1 G4:1 | E4:4 | C5:1 C5:1 Bb4:1 G4:1 | A4:4 |
C4:1 A4:1 G4:1 F4:1 | C4:4 | C4:1 A4:1 G4:1 F4:1 | D4:3 D4:1 | D4:1 Bb4:1 A4:1 G4:1 | C5:1 C5:1 C5:1 C5:1 | D5:1 C5:1 Bb4:1 G4:1 | F4:2 C5:2''',
 '''A4:1 A4:1 A4:2 | A4:1 A4:1 A4:2 | A4:1 C5:1 F4:1.5 G4:.5 | A4:4 | Bb4:1 Bb4:1 Bb4:1.5 Bb4:.5 | Bb4:1 A4:1 A4:1 A4:.5 A4:.5 | A4:1 G4:1 G4:1 A4:1 | G4:2 C5:2 |
A4:1 A4:1 A4:2 | A4:1 A4:1 A4:2 | A4:1 C5:1 F4:1.5 G4:.5 | A4:4 | Bb4:1 Bb4:1 Bb4:1.5 Bb4:.5 | Bb4:1 A4:1 A4:1 A4:.5 A4:.5 | C5:1 C5:1 Bb4:1 G4:1 | F4:4'''],
 ch=['F:4 | F:4 | F:4 | Bb:4 | Gm:4 | C7:4 | C7:4 | F:4 | F:4 | F:4 | F:4 | Bb:4 | Gm:4 | C7:4 | C7:4 | F:2 C7:2', 'F:4 | F:4 | F:4 | F:4 | Bb:4 | F:4 | G7:4 | C7:4 | F:4 | F:4 | F:4 | F:4 | Bb:4 | F:4 | C7:4 | F:4'],
 words=['''Dash- ing through the snow / In a one- horse o- pen sleigh, / O'er the fields we go, / Laugh- ing all the way. /
Bells on bob- tail ring, / Mak- ing spi- rits bright, / What fun it is to ride and sing / A sleigh- ing song to- night! / Oh,''',
 '''jin- gle bells, jin- gle bells, / Jin- gle all the way! / Oh what fun it is to ride / In a one- horse o- pen sleigh, hey! /
Jin- gle bells, jin- gle bells, / Jin- gle all the way! / Oh what fun it is to ride / In a one- horse o- pen sleigh!'''],
 parts=[0, 1], secs=[(0, 0, 2), (1, 0, 3), (1, 2, 4)])
S['wis'] = dict(t='We Wish You a Merry Christmas', by='West Country carol', hard=2, bpm=168, beats=3, style='waltz', pick=1, mel='''C4:1 |
F4:1 F4:.5 G4:.5 F4:.5 E4:.5 | D4:1 D4:1 D4:1 | G4:1 G4:.5 A4:.5 G4:.5 F4:.5 | E4:1 C4:1 C4:1 | A4:1 A4:.5 Bb4:.5 A4:.5 G4:.5 | F4:1 D4:1 C4:.5 C4:.5 | D4:1 G4:1 E4:1 | F4:2 C4:1 |
F4:1 F4:1 F4:1 | E4:2 E4:1 | F4:1 E4:1 D4:1 | C4:2 G4:1 | A4:1 G4:1 F4:1 | C5:1 C4:1 C4:.5 C4:.5 | D4:1 G4:1 E4:1 | F4:2''',
 ch='F:3 | Bb:3 | G7:3 | C:3 | A7:3 | Dm:3 | Bb:1 C7:2 | F:3 | F:3 | C:3 | G7:3 | C:3 | F:3 | F:3 | Bb:1 C7:2 | F:3',
 words=['''We / wish you a mer- ry Christ- mas, we / wish you a mer- ry Christ- mas, we / wish you a mer- ry Christ- mas and a hap- py new year! / Good
ti- dings we bring / to you and your kin, good / ti- dings for Christ- mas and a / hap- py new year!''',
 '''Oh / bring us some fig- gy pud- ding, oh / bring us some fig- gy pud- ding, oh / bring us some fig- gy pud- ding and a cup of good cheer! / Good
ti- dings we bring / to you and your kin, good / ti- dings for Christ- mas and a / hap- py new year!''',
 '''We / won't go un- til we get some, we / won't go un- til we get some, we / won't go un- til we get some, so _ bring some out here! / Good
ti- dings we bring / to you and your kin, good / ti- dings for Christ- mas and a / hap- py new year!'''],
 secs=[(0, 0, 2), (1, 0, 3), (2, 2, 4)])
S['dec'] = dict(t='Deck the Halls', by='Welsh tune, words Thomas Oliphant 1862', hard=3, bpm=150, beats=4, style='stride', pick=0, mel='''
C5:1.5 Bb4:.5 A4:1 G4:1 | F4:1 G4:1 A4:1 F4:1 | G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 | F4:1 E4:1 F4:2 | C5:1.5 Bb4:.5 A4:1 G4:1 | F4:1 G4:1 A4:1 F4:1 | G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 | F4:1 E4:1 F4:2 |
G4:1.5 A4:.5 Bb4:1 G4:1 | A4:1.5 Bb4:.5 C5:1 G4:1 | A4:.5 B4:.5 C5:1 D5:.5 E5:.5 F5:1 | E5:1 D5:1 C5:2 | C5:1.5 Bb4:.5 A4:1 G4:1 | F4:1 G4:1 A4:1 F4:1 | D5:.5 D5:.5 D5:.5 D5:.5 C5:1.5 Bb4:.5 | A4:1 G4:1 F4:2''',
 ch='F:4 | F:4 | C7:2 F:2 | F:1 C7:1 F:2 | F:4 | F:4 | C7:2 F:2 | F:1 C7:1 F:2 | C7:4 | F:3 C:1 | G7:1 C:1 G7:1 F:1 | C:1 G7:1 C:2 | F:4 | F:4 | Bb:2 F:2 | F:1 C7:1 F:2',
 words=['''Deck the halls with boughs of hol- ly, / Fa la la la la, la la la la! / 'Tis the sea- son to be jol- ly, / Fa la la la la, la la la la! /
Don we now our gay ap- par- el, / Fa la la, la la la, la la la! / Troll the an- cient Yule- tide ca- rol, / Fa la la la la, la la la la!''',
 '''See the bla- zing Yule be- fore us, / Fa la la la la, la la la la! / Strike the harp and join the cho- rus, / Fa la la la la, la la la la! /
Fol- low me in mer- ry mea- sure, / Fa la la, la la la, la la la! / While I tell of Yule- tide trea- sure, / Fa la la la la, la la la la!'''],
 secs=[(0, 0, 2), (1, 2, 4)])
S['sil'] = dict(t='Silent Night', by='Franz Xaver Gruber, 1818', hard=1, bpm=92, beats=3, style='lullaby', pick=0, mel=['''
G4:1.5 A4:.5 G4:1 | E4:3 | G4:1.5 A4:.5 G4:1 | E4:3 | D5:2 D5:1 | B4:3 | C5:2 C5:1 | G4:3 | A4:2 A4:1 | C5:1.5 B4:.5 A4:1 | G4:1.5 A4:.5 G4:1 | E4:3 |
A4:2 A4:1 | C5:1.5 B4:.5 A4:1 | G4:1.5 A4:.5 G4:1 | E4:3 | D5:2 D5:1 | F5:1.5 D5:.5 B4:1 | C5:3 | E5:3 | C5:1 G4:1 E4:1 | G4:1.5 F4:.5 D4:1 | C4:6''',
 '''D5:2 D5:1 | F5:1.5 D5:.5 B4:1 | C5:3 | E5:3 | C5:1 G4:1 E4:1 | G4:1.5 F4:.5 D4:1 | C4:6'''],
 ch=['C:3 | C:3 | C:3 | C:3 | G7:3 | G7:3 | C:3 | C:3 | F:3 | F:3 | C:3 | C:3 | F:3 | F:3 | C:3 | C:3 | G7:3 | G7:3 | C:3 | Am:3 | C:3 | G7:3 | C:3 | C:3', 'G7:3 | G7:3 | C:3 | Am:3 | C:3 | G7:3 | F:3 | C:3'],
 words=['''Si- _ lent night, ho- _ ly night, / All is calm, all is bright, / Round yon Vir- _ gin, Mo- ther and Child, / Ho- ly In- fant so ten- der and mild, /
Sleep in hea- ven- ly peace, _ / Sleep _ in hea- ven- ly peace.''', '''Sleep in hea- ven- ly peace, _ / Sleep _ in hea- ven- ly peace.'''],
 parts=[0, 1], secs=[(0, 0, 2), (1, 0, 4)])
S['god'] = dict(t='God Rest Ye Merry, Gentlemen', by='London carol, 1700s', hard=3, bpm=150, beats=4, style='drive', pick=1, mel='''E4:1 |
E4:1 B4:1 B4:1 A4:1 | G4:1 F#4:1 E4:1 D4:1 | E4:1 F#4:1 G4:1 A4:1 | B4:3 E4:1 | E4:1 B4:1 B4:1 A4:1 | G4:1 F#4:1 E4:1 D4:1 | E4:1 F#4:1 G4:1 A4:1 | B4:3 B4:1 |
C5:1 A4:1 B4:1 C5:1 | D5:1 E5:1 B4:1 A4:1 | G4:1 E4:1 F#4:1 G4:1 | A4:2 G4:1 A4:1 | B4:2 C5:1 B4:1 | B4:1 A4:1 G4:1 F#4:1 | E4:2 G4:.5 F#4:.5 E4:1 | A4:2 G4:1 A4:1 | B4:1 C5:1 D5:1 E5:1 | B4:1 A4:1 G4:1 F#4:1 | E4:3''',
 ch='Em:4 | Em:1 Bm:1 Em:1 D:1 | Em:1 D:1 G:1 Am:1 | B7:3 Em:1 | Em:4 | Em:1 Bm:1 Em:1 D:1 | Em:1 D:1 G:1 Am:1 | B7:3 Em:1 | Am:4 | G:1 C:1 G:1 D:1 | Em:2 D:1 G:1 | D:4 | G:2 C:1 G:1 | G:1 D:1 C:1 B7:1 | Em:4 | D:4 | G:1 Am:1 G:1 C:1 | G:1 D:1 C:1 B7:1 | Em:4',
 words=['''God / rest ye mer- ry, gen- tle- men, let / no- thing you dis- may, / Re- mem- ber Christ our Sa- vi- our was / born on Christ- mas Day, / To
save us all from Sa- tan's pow'r when / we were gone a- stray. / O _ ti- dings of com- fort and _ joy, / Com- fort and joy, / O _ ti- _ dings of com- fort and _ joy.''',
 '''In / Beth- le- hem, in Is- ra- el, this / bless- ed Babe was born, / And laid with- in a man- _ ger, up- / on this bless- ed morn, / The
which His Mo- ther Ma- _ ry did / no- thing take in scorn. / O _ ti- dings of com- fort and _ joy, / Com- fort and joy, / O _ ti- _ dings of com- fort and _ joy.'''],
 secs=[(0, 0, 2), (1, 0, 4)])
S['har'] = dict(t='Hark! the Herald Angels Sing', by='Mendelssohn 1840, words Charles Wesley', hard=2, bpm=114, beats=4, style='hymn', pick=0, mel=['''
D4:1 G4:1 G4:1.5 F#4:.5 | G4:1 B4:1 B4:1 A4:1 | D5:1 D5:1 D5:1 C5:1 | B4:1 A4:1 B4:2 | D4:1 G4:1 G4:1.5 F#4:.5 | G4:1 B4:1 B4:1 A4:1 | D5:1 A4:1 A4:1.5 G4:.5 | F#4:1 E4:1 D4:2 |
D5:1 D5:1 D5:1 G4:1 | C5:1 B4:1 B4:1 A4:1 | D5:1 D5:1 D5:1 G4:1 | C5:1 B4:1 B4:1 A4:1 | E5:1 E5:1 E5:1 D5:1 | C5:1 B4:1 C5:2 | A4:1 B4:.5 C5:.5 D5:1.5 G4:.5 | G4:1 A4:1 B4:2 |
E5:1.5 E5:.5 E5:1 D5:1 | C5:1 B4:1 C5:2 | A4:1 B4:.5 C5:.5 D5:1.5 G4:.5 | G4:1 A4:1 G4:2''', '''E5:1.5 E5:.5 E5:1 D5:1 | C5:1 B4:1 C5:2 | A4:1 B4:.5 C5:.5 D5:1.5 G4:.5 | G4:1 A4:1 G4:2'''],
 ch=['G:4 | G:3 D:1 | G:3 D7:1 | G:1 D:1 G:2 | G:4 | G:3 D:1 | D:2 A7:2 | D:1 A7:1 D:2 | G:4 | C:1 G:2 D:1 | G:4 | C:1 G:2 D:1 | C:3 G:1 | Am:1 E7:1 Am:2 | D7:2 G:2 | G:1 D:1 G:2 | C:3 G:1 | Am:1 E7:1 Am:2 | D7:2 G:2 | G:1 D7:1 G:2', 'C:3 G:1 | Am:1 E7:1 Am:2 | D7:2 G:2 | G:1 D7:1 G:2'],
 words=['''Hark! the her- ald an- gels sing, _ / Glo- ry to the new- born King, / Peace on earth, and mer- cy mild, _ / God and sin- ners re- con- ciled. /
Joy- ful, all ye na- tions, rise, _ / Join the tri- umph of the skies, _ / With th'an- gel- ic host pro- claim, / Christ is _ born in Beth- le- hem. /
Hark! the her- ald an- gels sing, / Glo- ry _ to the new- born King.''', '''Hark! the her- ald an- gels sing, / Glo- ry _ to the new- born King!'''],
 parts=[0, 1], secs=[(0, 0, 3), (1, 0, 4)])
S['com'] = dict(t='O Come, All Ye Faithful', by='J. F. Wade 1751, words F. Oakeley 1841', hard=2, bpm=112, beats=4, style='hymn', pick=1, mel=['''G4:1 |
G4:2 D4:1 G4:1 | A4:2 D4:2 | B4:1 A4:1 B4:1 C5:1 | B4:2 A4:1 G4:1 | G4:2 F#4:1 E4:1 | F#4:1 G4:1 A4:1 B4:1 | F#4:2 E4:1.5 D4:.5 | D4:4 | D5:2 C5:1 B4:1 | C5:2 B4:2 | A4:1 B4:1 G4:1 A4:1 | F#4:1.5 E4:.5 D4:1 G4:1 |
G4:1 F#4:1 G4:1 A4:1 | G4:2 D4:1 B4:1 | B4:1 A4:1 B4:1 C5:1 | B4:2 A4:1 B4:1 | C5:1 B4:1 A4:1 G4:1 | F#4:2 G4:1 C5:1 | B4:2 A4:1.5 G4:.5 | G4:3 G4:1''',
 '''G4:1 F#4:1 G4:1 A4:1 | G4:2 D4:1 B4:1 | B4:1 A4:1 B4:1 C5:1 | B4:2 A4:1 B4:1 | C5:1 B4:1 A4:1 G4:1 | F#4:2 G4:1 C5:1 | B4:2 A4:1.5 G4:.5 | G4:4'''],
 ch=['G:4 | D:4 | G:1 D:1 G:1 C:1 | G:2 D:1 G:1 | Em:2 B7:1 Em:1 | D:1 G:1 D:1 G:1 | D:2 A7:2 | D:4 | G:2 D7:1 G:1 | D7:2 G:2 | D:1 G:1 Em:1 D:1 | D:3 G:1 | G:1 D:1 G:1 D:1 | G:4 | G:1 D:1 G:1 C:1 | G:2 D:1 G:1 | C:1 G:1 D:1 Em:1 | D:2 G:1 C:1 | G:2 D7:2 | G:4',
  'G:1 D:1 G:1 D:1 | G:4 | G:1 D:1 G:1 C:1 | G:2 D:1 G:1 | C:1 G:1 D:1 Em:1 | D:2 G:1 C:1 | G:2 D7:2 | G:4'],
 words=['''O / come, all ye faith- ful, / Joy- ful and tri- um- phant, O / come ye, O come _ ye to Beth- le- _ hem. /
Come and be- hold Him, / Born the King of An- _ gels; O / come, let us a- dore Him, O / come, let us a- dore Him, O / come, let us a- dore Him, / Christ _ the _ Lord. O''',
 '''come, let us a- dore Him, O / come, let us a- dore Him, O / come, let us a- dore Him, / Christ _ the _ Lord!'''],
 parts=[0, 1], secs=[(0, 0, 2), (1, 0, 4)])
S['joy'] = dict(t='Joy to the World', by='Lowell Mason 1839, words Isaac Watts 1719', hard=3, bpm=102, beats=2, style='hymn', pick=0, mel='''
D5:1 C#5:.75 B4:.25 | A4:1.5 G4:.5 | F#4:1 E4:1 | D4:1.5 A4:.5 | B4:1.5 B4:.5 | C#5:1.5 C#5:.5 | D5:1.5 D5:.5 | D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 D5:.5 | D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 F#4:.5 |
F#4:.5 F#4:.5 F#4:.5 F#4:.25 G4:.25 | A4:1.5 G4:.25 F#4:.25 | E4:.5 E4:.5 E4:.5 E4:.25 F#4:.25 | G4:1.5 F#4:.25 E4:.25 | D4:.5 D5:1 B4:.5 | A4:.75 G4:.25 F#4:.5 G4:.5 | F#4:1 E4:1 | D4:2''',
 ch='D:2 | D:2 | D:1 A7:1 | D:2 | G:2 | A7:2 | D:2 | D:2 | D:2 | D:2 | D:2 | D:2 | D:2 | A7:2 | A7:2 | D:1 G:1 | D:2 | D:1 A7:1 | D:2',
 words=['''Joy to the world, the Lord is come! / Let earth re- ceive her King! / Let ev- _ 'ry _ heart _ _ pre- pare _ Him _ room, _ _ / And
heav'n and na- ture _ sing, / And _ heav'n and na- ture _ sing, / And _ heav'n, and heav'n, and _ na- _ ture _ sing!''',
 '''Joy to the earth, the Sa- viour reigns! / Let men their songs em- ploy, / While fields _ and _ floods, _ _ rocks, hills _ and _ plains _ _ / Re-
peat the sound- ing _ joy, / Re- _ peat the sound- ing _ joy, / Re- _ peat, re- peat _ _ the _ sound- ing joy!'''],
 secs=[(0, 0, 3), (1, 2, 4)])
S['din'] = dict(t='Ding Dong Merrily on High', by='French dance tune 1589, words G. R. Woodward', hard=4, bpm=176, beats=4, style='stride', pick=0, mel=['''
G4:1 G4:1 A4:.5 G4:.5 F#4:.5 E4:.5 | D4:3 D4:1 | E4:1 G4:1 G4:1 F#4:1 | G4:2 G4:2 | G4:1 G4:1 A4:.5 G4:.5 F#4:.5 E4:.5 | D4:3 D4:1 | E4:1 G4:1 G4:1 F#4:1 | G4:2 G4:2''',
 '''D5:1.5 C5:.5 B4:.5 C5:.5 D5:.5 B4:.5 | C5:1.5 B4:.5 A4:.5 B4:.5 C5:.5 A4:.5 | B4:1.5 A4:.5 G4:.5 A4:.5 B4:.5 G4:.5 | A4:1.5 G4:.5 F#4:.5 G4:.5 A4:.5 F#4:.5 | G4:1.5 F#4:.5 E4:.5 F#4:.5 G4:.5 E4:.5 | F#4:1.5 E4:.5 D4:1 D4:1 | E4:1 G4:1 G4:1 F#4:1 | G4:2 G4:2'''],
 ch=['G:2 Am:1 D:1 | G:4 | C:2 G:1 D:1 | G:4 | G:2 Am:1 D:1 | G:4 | C:2 G:1 D:1 | G:4', 'G:4 | Am:4 | Em:4 | D:4 | Em:4 | D:4 | C:2 G:1 D:1 | G:4'],
 words=['''Ding dong! mer- ri- ly on high, / In heav'n the bells are ring- ing; / Ding dong! ve- ri- ly the sky / Is riv'n with an- gel sing- ing.''',
 '''Glo- _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ ri- a, / Ho- san- na in ex- cel- sis!''',
 '''E'en so here be- low, be- low, / Let stee- ple bells be swun- gen, / And i- o, i- o, i- o, / By priest and peo- ple sun- gen.'''],
 parts=[0, 1, 0], secs=[(0, 0, 2), (1, 0, 3), (2, 0, 3), (1, 0, 4)])
ORDER = ['wen', 'sil', 'jin', 'wis', 'har', 'com', 'dec', 'god', 'joy', 'din']
from songs2 import S2, ORDER2
CAROLS = ORDER; S.update(S2); ORDER = ORDER + ORDER2
