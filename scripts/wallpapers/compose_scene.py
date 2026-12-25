#!/usr/bin/env python3
"""Full static composites of an accepted scene with the shared sky and weather: season, day/night, lying snow, wet ground, fog, rain, falling leaves.
Reads only layers from the repository. One frozen moment, not an animation. Used for PREVIEW and as evidence for shared:LEAF_PARTICLES."""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

# rows where paved ground meets the wall it mirrors, and position of sun and moon (x, y, moon diameter)
SCENES = {'wiskitki-kosciol': dict(contact=846, moon=(1560, 150, 74), sun=(1560, 140)), 'mszczonow-kosciol': dict(contact='mszczonow', moon=(1440, 170, 74), sun=(1450, 150)),
          'grodzisk-mazowiecki-kosciol': dict(contact=880, moon=(1235, 170, 74), sun=(1240, 160), own_wet=1), 'skierniewice-palac-prymasowski': dict(contact=716, moon=(1330, 120, 62), sun=(1350, 110), own_wet=1, glow_behind_plants=1),
          'zyrardow-hiellego': dict(contact='hiellego', moon=(560, 150, 62), sun=(600, 120), own_wet=1, trees_front=1, fog=((130, 1.25), (150, 1.35), (330, 1.9))),
          'zyrardow-kosciol': dict(contact='paving', moon=(1300, 170, 70), sun=(1290, 150), own_wet=1, lit_plants=1, yard=833, fog=((30, 1.25), (110, 1.15), (330, 1.9))),
          'warszawa-pkin': dict(contact=733, moon=(740, 170, 70), sun=(730, 150), own_wet=1, trees_front=1, lit_plants=1, city=1, fog=((-10, 1.7), (110, 2.9), (70, 1.2))),
          'krakow-sukiennice': dict(contact=((170, 550, 850, 1200, 1590), (798, 796, 794, 792.5, 790.5)), moon=(560, 150, 70), sun=(560, 140), own_wet=1, fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'gdansk-zuraw': dict(contact=((0, 566, 590, 650, 735, 752, 830, 950, 1018, 1040, 1090, 1150, 1164, 1671), (722, 722, 725, 727, 724, 724, 727, 727, 724, 727, 727, 724, 722, 722)), moon=(420, 170, 70), sun=(400, 150), own_wet=1, lit_plants=1, lit_reach=(7, 1), fog=((10, 1.7), (110, 2.3), (170, 1.5))),
          'poznan-ratusz': dict(contact=((0, 104, 265, 396, 506, 594, 595, 1073, 1074, 1130, 1182, 1560, 1671), (890, 887, 883, 878, 874.5, 864.5, 874, 874, 862, 867, 873, 872.5, 875)), moon=(1330, 190, 70), sun=(1340, 170), own_wet=1, fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'wroclaw-ratusz': dict(contact=((0, 235, 241, 320, 400, 470, 560, 640, 720, 800, 860, 950, 1080, 1300, 1335, 1405, 1425, 1671), (836, 836, 839, 839, 841, 843, 845, 848, 850, 852, 854, 854, 851, 851, 848, 847, 838, 841)), moon=(330, 210, 70), sun=(330, 190), own_wet=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'lodz-manufaktura': dict(contact=((0, 78, 148, 233, 340, 567, 624, 760, 920, 1100, 1160, 1220, 1671), (811, 808, 803, 799, 790, 777, 775, 767.5, 759.5, 751, 748.5, 745, 745)), moon=(1360, 190, 70), sun=(1360, 170), own_wet=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'katowice-spodek': dict(contact=((0, 20, 200, 440, 767, 850, 905, 1170, 1300, 1480, 1615, 1671), (718, 719, 732, 730, 728, 735, 735, 731.5, 727, 704, 702, 698)), moon=(330, 170, 70), sun=(330, 150), own_wet=1, trees_front=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'gdynia-dar-pomorza': dict(contact=((0, 326, 1455, 1671), (782, 782, 790.5, 790.5)), moon=(1530, 200, 70), sun=(1530, 180), own_wet=1, back_plants=1, splashes=70, lit_reach=(7, 1), fog=((10, 1.7), (110, 2.3), (170, 1.5))),
          'szczecin-waly-chrobrego': dict(contact=((0, 18, 19, 110, 300, 400, 489, 512, 559, 592, 640, 700, 770, 840, 910, 980, 1040, 1088, 1121, 1168, 1184, 1270, 1400, 1585, 1652, 1653, 1671), (836, 836, 861.6, 861.6, 860.4, 859.4, 855, 854, 856, 858, 862, 865.4, 867, 867.6, 867, 865.4, 862, 858, 856, 854, 855.5, 859.4, 861, 862, 862.8, 836, 836)), moon=(612, 190, 70), sun=(612, 170), own_wet=1, snow_over_windows=1, lit_reach=(7, 1), fog=((-190, 1.7), (110, 2.3), (70, 1.2))),
          'bydgoszcz-spichrze': dict(contact=((0, 343, 344, 450, 538, 617, 618, 870, 1232, 1432, 1671), (697, 702.6, 700, 699, 701, 703, 735, 738.5, 742, 743.6, 744.6)), moon=(420, 190, 70), sun=(400, 160), own_wet=1, trees_front=1, lit_plants=1, splashes=70, lit_reach=(7, 1), fog=((40, 1.7), (130, 2.3), (170, 1.5))),
          'torun-ratusz': dict(contact=((0, 299, 300, 420, 560, 700, 830, 960, 1100, 1250, 1384, 1385, 1671), (852, 852, 853, 858, 862, 866.5, 870, 865, 860.5, 857, 853, 852, 852)), moon=(1180, 190, 70), sun=(330, 190), own_wet=1, trees_front=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'lublin-brama-krakowska': dict(contact=((0, 170, 404, 435, 530, 552, 553, 661, 662, 794, 830, 1100, 1240, 1470, 1575, 1671), (884, 880, 875, 878, 877, 875, 873, 873, 873, 874, 866, 873, 875, 880, 877, 853)), moon=(1130, 190, 70), sun=(1130, 170), own_wet=1, trees_front=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'rzeszow-ratusz': dict(contact=((0, 120, 228, 440, 520, 672, 808, 860, 914, 928, 990, 1045, 1100, 1160, 1212, 1278, 1350, 1375, 1480, 1555, 1592, 1672), (859, 855, 851.5, 848, 843, 839.5, 836, 832, 829.5, 858, 858, 860, 862, 864.5, 866, 868.5, 870.5, 869, 859.5, 853.5, 851.5, 849)), moon=(730, 170, 70), sun=(700, 170), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((402, 422), (516, 439), 190), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'bialystok-palac-branickich': dict(contact=((0, 390, 391, 1327, 1328, 1671), (589, 589, 579, 579, 589, 589)), moon=(440, 170, 70), sun=(440, 160), own_wet=1, lit_plants=1, splashes=150, lit_reach=(7, 1), fog=((10, 1.7), (110, 2.3), (170, 1.5))),
          'olsztyn-zamek': dict(contact=708, moon=(890, 170, 70), sun=(890, 160), own_wet=1, lit_plants=1, splashes=18, lit_reach=(7, 1), fog=((10, 1.7), (60, 2.0), (190, 1.5))),
          'opole-ratusz': dict(contact=((0, 242, 243, 417, 533, 640, 740, 846, 1044, 1080, 1180, 1240, 1330, 1373, 1374, 1412, 1440, 1490, 1571, 1572, 1671), (854, 853, 860, 863, 865.5, 867, 868, 868, 869, 870, 873, 875, 874.5, 882, 882, 879, 877.5, 874, 865, 850, 848)), moon=(880, 170, 70), sun=(880, 160), own_wet=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'kielce-palac-biskupow': dict(contact=((0, 30, 31, 90, 131, 183, 218, 219, 392, 393, 625, 640, 672, 745, 777, 854, 882, 966, 990, 1008, 1220, 1221, 1393, 1426, 1427, 1467, 1468, 1515, 1521, 1580, 1606, 1671), (859, 859, 853, 853, 854, 850, 850, 850, 849, 846, 847, 847.5, 843, 847.5, 847, 846, 847.5, 843, 847.5, 849, 851, 855, 858, 863, 865, 865, 874, 874, 885, 885, 901, 902)), moon=(860, 190, 70), sun=(860, 170), own_wet=1, lit_plants=1, lit_reach=(7, 1), fog=((10, 1.7), (110, 2.3), (70, 1.2))),
          'radom-ratusz': dict(contact=((0, 84, 85, 92, 93, 299, 300, 398, 399, 552, 553, 940, 941, 1200, 1201, 1642, 1643, 1671), (802, 802, 804, 804, 802.5, 804, 805.5, 805.5, 807, 807, 806.5, 806.5, 813.5, 813.5, 808, 808, 806, 806)), moon=(1040, 190, 70), sun=(1040, 170), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((424, 700), (906, 700), 190), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'czestochowa-jasna-gora': dict(contact=((0, 9, 10, 70, 71, 183, 184, 236, 237, 251, 252, 355, 356, 387, 388, 395, 396, 612, 613, 652, 653, 750, 751, 761, 762, 805, 806, 903, 904, 951, 952, 1074, 1107, 1167, 1190, 1313, 1447, 1671), (860, 860, 861, 861, 858, 857.5, 858, 857, 856.5, 856.5, 858, 858, 855, 855, 850.5, 850.5, 851, 847.5, 852, 852, 854.5, 854.5, 852, 852, 852.5, 852.5, 851.5, 851.5, 852, 852, 850.5, 849.5, 848, 838.5, 835, 837, 845, 853)), moon=(915, 190, 70), sun=(915, 170), own_wet=1, back_plants=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'bielsko-biala-ratusz': dict(contact=((0, 60, 61, 325, 344, 345, 836, 837, 850, 1160, 1171, 1172, 1575, 1576, 1671), (878.5, 878.5, 877.5, 885, 885, 897, 889, 885.5, 885.5, 882, 880, 880.5, 876.5, 871.5, 871)), moon=(300, 190, 70), sun=(300, 170), own_wet=1, back_plants=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'gliwice-radiostacja': dict(contact=((0, 1077, 1078, 1293, 1294, 1671), (848, 848, 845.5, 845.5, 848, 848)), moon=(1180, 230, 70), sun=(1180, 200), own_wet=1, back_plants=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'zabrze-wieza-cisnien': dict(contact=((0, 474, 475, 1103, 1104, 1671), (841, 841, 848, 848, 841, 841)), moon=(1390, 230, 70), sun=(1390, 200), own_wet=1, back_plants=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'sopot-molo': dict(contact=606, moon=(560, 190, 70), sun=(560, 170), own_wet=1, back_plants=1, lit_plants=1, splashes=60, lit_reach=(7, 1), fog=((0, 1.7), (80, 2.0), (190, 1.5))),
          'elblag-brama-targowa': dict(contact=((0, 88, 285, 300, 333, 372, 445, 483, 510, 551, 552, 749, 750, 943, 944, 1055, 1216, 1328, 1423, 1528, 1671), (938, 934, 934, 914, 913, 903, 884, 873, 859, 839, 826, 826, 839, 839, 826, 829, 846.5, 858, 875, 886, 904)), moon=(1140, 200, 70), sun=(1140, 180), yard=826.5, own_wet=1, back_plants=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'kalisz-ratusz': dict(contact=((0, 222, 360, 474, 475, 779, 813, 989, 1189, 1190, 1343, 1456, 1671), (851.5, 849, 845, 846, 854.7, 857.8, 856, 856.5, 843.6, 847, 850, 852.5, 859)), moon=(1130, 200, 70), sun=(1130, 180), own_wet=1, lit_plants=1, tree_lamps=((275, 671), (1478, 631), 170), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'gorzow-katedra': dict(contact=((0, 531, 532, 701, 765, 1029, 1030, 1671), (840, 840, 857, 856.3, 860.4, 860, 852.7, 857.5)), moon=(1330, 230, 70), sun=(1330, 200), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((1180, 641), (1520, 635), 150), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'zielona-gora-ratusz': dict(contact=((0, 441, 442, 621, 894, 895, 1274, 1275, 1671), (838, 838, 845.8, 870, 860.6, 853.4, 838.4, 840, 822.5)), moon=(1330, 210, 70), sun=(1330, 190), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((478, 672), (1034, 678), (1392, 696), 170), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'plock-wzgorze-tumskie': dict(contact=((0, 830, 900, 960, 1010, 1050, 1082, 1108, 1109, 1671), (512, 514, 530, 545, 561, 578, 594, 611, 531, 531)), moon=(1290, 190, 70), sun=(1290, 170), own_wet=1, trees_front=1, lit_plants=1, splashes=36, tree_lamps=((752, 772), (896, 733), (600, 818), 130), lit_reach=(7, 1), fog=((20, 1.7), (110, 2.3), (170, 1.5))),
          'legnica-kramy-sledziowe': dict(contact=801, moon=(1520, 150, 70), sun=(1520, 140), own_wet=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'tarnow-ratusz': dict(contact=((0, 515, 516, 696, 811, 828, 950, 977, 1157, 1158, 1186, 1450, 1671), (818, 818, 837, 833, 833.5, 846, 857, 860, 854, 827.5, 828.5, 838, 843)), moon=(1330, 210, 70), sun=(1330, 190), own_wet=1, trees_front=1, lit_plants=1, lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'koszalin-katedra': dict(contact=((0, 268, 270, 440, 730, 940, 1060, 1163, 1420, 1671), (829, 829, 812, 807, 806, 801, 797, 784, 778, 764)), moon=(930, 170, 70), sun=(930, 150), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((512, 660), (1637, 680), 130), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'slupsk-ratusz': dict(contact=812, moon=(1430, 190, 70), sun=(1430, 180), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((664, 742), (1064, 742), 150), lit_reach=(7, 1), fog=((0, 1.7), (110, 2.3), (70, 1.2))),
          'walbrzych-ksiaz': dict(contact=600, moon=(660, 150, 70), sun=(660, 140), own_wet=1, trees_front=1, lit_plants=1, tree_lamps=((470, 560), (740, 590), (1020, 570), (1240, 570), 95), lit_reach=(7, 1), fog=((-30, 1.7), (110, 2.3), (170, 1.5))),
          'region-tatry': dict(contact=657, moon=(240, 120, 70), sun=(240, 110), own_wet=1, trees_front=1, lit_plants=1, fog=((14, 1.9), (70, 2.0), (190, 1.6))),
          'region-beskidy': dict(contact=640, moon=(300, 170, 70), sun=(300, 150), own_wet=1, ridge=1, fog=((30, 2.0), (90, 1.9), (240, 1.6))),
          'region-bieszczady': dict(contact=560, moon=(300, 100, 70), sun=(300, 90), own_wet=1, ridge=1, fog=((-30, 1.9), (150, 1.7), (330, 1.6))),
          'region-karkonosze': dict(contact=640, moon=(1010, 150, 70), sun=(1010, 140), own_wet=1, ridge=1, trees_front=1, fog=((-60, 2.0), (70, 1.9), (260, 1.6))),
          'region-baltyk': dict(contact=426, moon=(430, 160, 70), sun=(430, 140), own_wet=1, ridge=1, fog=((40, 1.7), (250, 1.7), (330, 2.0))),
          'region-mazury': dict(contact=424, moon=(560, 150, 70), sun=(560, 140), own_wet=1, far_plants=530, fog=((22, 1.6), (250, 1.7), (330, 2.0))),
          'region-kaszuby': dict(contact=474, moon=(1180, 150, 70), sun=(1180, 140), own_wet=1, far_plants=650, fog=((10, 1.5), (190, 1.7), (330, 2.0))),
          'region-jura': dict(contact=490, moon=(560, 150, 70), sun=(560, 140), own_wet=1, ridge=1, fog=((-40, 1.7), (130, 1.7), (330, 1.8))),
          'region-bialowieza': dict(contact=400, moon=(814, 74, 62), sun=(814, 70), own_wet=1, ridge=1, fog=((10, 1.7), (130, 1.7), (330, 2.0))),
          'region-roztocze': dict(contact=480, moon=(900, 110, 70), sun=(900, 104), own_wet=1, ridge=1, splashes=150, fog=((-214, 1.4), (16, 1.6), (406, 2.0))),
          'region-pojezierze-pomorskie': dict(contact=312, moon=(870, 120, 70), sun=(870, 110), own_wet=1, ridge=1, fog=((14, 1.5), (190, 1.7), (480, 2.0))),
          'region-zulawy': dict(contact=640, moon=(560, 170, 70), sun=(560, 150), own_wet=1, ridge=1, lit_plants=1, lit_reach=(5, 5), fog=((-60, 1.6), (90, 1.7), (330, 2.0))),
          'region-dolina-wisly': dict(contact=240, moon=(1080, 88, 62), sun=(1080, 84), own_wet=1, ridge=1, fog=((30, 1.2), (90, 1.0), (330, 1.9))),
          'region-mazowsze': dict(contact=640, moon=(1430, 170, 70), sun=(1430, 160), own_wet=1, ridge=1, fog=((-14, 1.5), (90, 1.5), (400, 2.1)))}
# tree_lamps: centres of the lamps beside a front tree and the reach of their light on its trunk and crown; own_wet: plants of ground_<season> darken evenly instead of showing the material classes hidden behind them; glow_behind_plants: lighting.json order, plants cover light_glow; fog: drop of each fog layer below the nearest contact row and its scale; trees_front: trees rooted in the paving of BASE front, drawn after it; contact as two lists: foot row of the wall by column; contact 'paving': each paved row mirrors what stands on the nearest foot above it in its own column; lit_plants: ground_<season> takes lamp light the way snow does; yard: above this row ground_<season> inside occlusion_back lies behind the fence, so fog is drawn over it; lit_reach: how far lamp light spreads over snow beside a lit surface, rows and columns; back_plants: trunks_back and crowns_back cover the lit wall and windows behind them; splashes: number of impacts where the paving is only a strip; snow_over_windows: snow_cover_back on a balustrade stands in front of the lit windows; city: windows inside occlusion_back light up behind the trees of the back plane; far_plants: above this row ground_<season> stands far off, under the near fog, the rest is drawn last
PRESETS = {  # name: season, night, sky, options
    'spring_day': dict(season='spring', sky=['sun', 'cumulus']), 'summer_day': dict(season='summer', sky=['sun', 'cirrus']), 'autumn_clear_night': dict(season='autumn', night=1, sky=['moon']),
    'autumn_rain_wet': dict(season='autumn', sky=['overcast'], wet=1, fx='rain'), 'winter_clear_snow': dict(season='winter', sky=['sun', 'cirrus'], snow=1), 'fog_depth': dict(season='autumn', sky=['overcast'], fx='fog'),
    'winter_night_snow': dict(season='winter', night=1, sky=['moon'], snow=1), 'autumn_wet_day': dict(season='autumn', sky=['sun', 'cirrus'], wet=1), 'autumn_wet_night': dict(season='autumn', night=1, sky=['moon'], wet=1),
    'autumn_leaves_day': dict(season='autumn', sky=['sun', 'cumulus'], fx='leaves'), 'autumn_leaves_night': dict(season='autumn', night=1, sky=['moon'], fx='leaves')}


class Scene:
    def __init__(s, folder, shared):
        s.d, s.sh, s.used = Path(folder), Path(shared), {}; s.name = s.d.name; s.cfg = SCENES[s.name]; s.W, s.H = Image.open(s.d / 'base_reference.png').size; s.y, s.x = np.mgrid[0:s.H, 0:s.W].astype(float)
        s.base = s.rd('base_reference'); s.lum = s.base[..., :3] @ [.299, .587, .114]; s.occ = {p: s.rd('occlusion_' + p)[..., 3:] / 255. for p in ('back', 'main', 'front')}; s.ls = s.rd('light_on_surfaces')
        c = s.cfg['contact']; s.contact = np.where(s.y < 879, 850., np.where((s.x > 535) & (s.x < 1141), 937., 923.)) if c == 'mszczonow' else np.interp(s.x, [0, 200, 300, 400, 480, 520, 790, 905, 1190, 1515, 1672], [880, 793, 748, 705, 672, 668, 688, 697, 731, 768, 780]) if c == 'hiellego' else s.feet() if c == 'paving' else np.interp(s.x, *c) if isinstance(c, tuple) else np.full((s.H, s.W), float(c)); s.cmin = 836. if c == 'paving' else float(s.contact.min())

    def feet(s):
        m = s.rd('wetness_mask'); pave = ndi.binary_opening((abs(m[..., :3] - [0, 120, 255]).max(2) < 4) & (m[..., 3] > 0), np.ones((2, 7))); pave = ndi.binary_closing(np.pad(pave, 4, mode='edge'), np.ones((3, 5)))[4:-4, 4:-4]      # lone pixels and joints are not feet
        f = np.maximum.accumulate(np.where(pave, 0, s.y + 1), axis=0); return np.where(pave, ndi.gaussian_filter1d(ndi.median_filter(f, (1, 9)), 1.5, axis=1), f)

    def rd(s, n):
        p = s.d / f'{n}.png'
        if not p.exists(): return np.zeros((s.H, s.W, 4))                       # documented waiver in the stage metadata
        s.used.setdefault('scene', set()).add(p.name); return np.array(Image.open(p).convert('RGBA')).astype(float)

    def tex(s, n): s.used.setdefault('shared', set()).add(f'{n}.png'); return Image.open(s.sh / f'{n}.png').convert('RGBA')

    def paint(s, im, v): im.alpha_composite(Image.fromarray(np.asarray(v, float).round().clip(0, 255).astype(np.uint8)))

    def emit(s, im, n, lo, hi, t, part=None):
        m = s.rd(n)
        if part is not None: m[..., 3:] *= part
        if n == 'windows_mask' and (s.d / 'lighting.json').exists():                                                     # suggested evening state, where lighting.json has one
            for w in json.loads((s.d / 'lighting.json').read_text())['sources']['windows']:
                if 'level' in w: x0, y0, x1, y1 = w['bbox_xyxy']; m[y0:y1, x0:x1, 3] *= w['level']
        t = np.clip((s.lum - t[0]) / (t[1] - t[0]), 0, 1)[..., None]; m[..., :3] = np.array(lo) * (1 - t) + np.array(hi) * t; s.paint(im, m)

    def lit(s, f, k):   # lamp light on snow: strength from light_on_surfaces, colour of the snow; slivers beside posts and bars are ignored
        w = ndi.gaussian_filter(ndi.grey_dilation(ndi.grey_opening(s.ls[..., 3] / 255., (1, 7)), s.cfg.get('lit_reach', (7, 21))), 3)[..., None]; v = f * k; v[..., :3] = f[..., :3] * (k[:3] * (1 - w) + w * np.array([1.0, .87, .63]) * 1.05); return v

    def sky(s, night, parts, cloud_shift=0):
        if parts and not isinstance(parts[0], str): return Image.new('RGBA', (s.W, s.H), tuple(parts) + (255,))      # flat colour for edge checks
        im = s.tex('sky_night' if night else 'sky_day').resize((s.W, s.H), 3); full = lambda n: s.tex(n).resize((s.W, s.H), 3); k = np.array([.34, .40, .56, 1]) if night else np.ones(4)
        def put(n, x, y, w, gain=1.):
            t = np.asarray(s.tex(n).resize((w, w), 1)).astype(float) * [1, 1, 1, gain]; c = Image.new('RGBA', im.size); c.paste(Image.fromarray(t.round().astype(np.uint8)), (round(x - w / 2), round(y - w / 2))); im.alpha_composite(c)
        def glow(n, x, y, w, gain=1.):   # halos add light (screen); source-over would grey the sky
            t = np.zeros((s.H + 2 * w, s.W + 2 * w, 4)); h = np.asarray(s.tex(n).resize((w, w), 3)).astype(float); y0, x0 = round(y - w / 2) + w, round(x - w / 2) + w; t[y0:y0 + w, x0:x0 + w] = h; t = t[w:-w, w:-w]
            b = np.asarray(im).astype(float); e = 1 - (1 - b[..., :3] / 255) * (1 - np.clip(t[..., :3] / 255 * t[..., 3:] / 255 * gain, 0, 1)); im.paste(Image.fromarray((e * 255).round().astype(np.uint8)).convert('RGBA'))
        if night: im.alpha_composite(full('stars'))
        if 'moon' in parts: x, y, w = s.cfg['moon']; glow('moon_halo', x, y, w * 6); put('moon_disc', x, y, w)
        if 'sun' in parts: x, y = s.cfg['sun']; glow('sun_halo', x, y, 860); put('sun_disc', x, y, 110)
        for n in ('cirrus', 'cumulus'):
            if n in parts: s.paint(im, np.asarray(full('cloud_' + n)).astype(float) * k * [1, 1, 1, .85])
        if 'overcast' in parts:   # overcast texture is translucent: a flat grey deck closes the blue behind it
            g = np.linspace(0, 1, s.H)[:, None, None]; deck = np.broadcast_to((1 - g) * [140, 147, 156, 236] + g * [186, 191, 196, 236], (s.H, s.W, 4)); s.paint(im, deck * k); big = s.tex('cloud_overcast').resize((round(s.W * 1.5), round(s.H * 1.55)), 3); o = np.asarray(big.crop((round(s.W * .22), round(s.H * .28), round(s.W * .22) + s.W, round(s.H * .28) + s.H))).astype(float); s.paint(im, o * k); s.paint(im, o[:, ::-1] * k * [1, 1, 1, .7])
        return im

    def fog(s, n, bottom, scale, dx, gain):
        t = s.tex(n); w = t.resize((round(t.width * scale), round(t.height * scale)), 1); c = Image.new('RGBA', (s.W, s.H)); y = round(bottom - .93 * w.height)
        for x in range(-(dx % w.width), s.W, w.width): c.paste(w, (x, y))
        return np.asarray(c).astype(float) * [1, 1, 1, gain]

    def rain(s, n, scale, dx, dy, gain):
        t = s.tex(n); k = round(t.width * scale); w = np.asarray(t.resize((k, k), 1)); return np.tile(np.roll(w, (dy, dx), (0, 1)), (s.H // k + 1, s.W // k + 1, 1))[:s.H, :s.W].astype(float) * [1, 1, 1, gain]

    def leaves(s, crowns, count, lo, hi, seed, kinds, spread):
        """Leaves drift down and sideways from the crowns that exist in the scene."""
        r = np.random.default_rng(seed); t = s.tex('leaf_particles'); c = Image.new('RGBA', (s.W, s.H)); m = ndi.zoom(np.maximum.reduce(crowns), .125, order=1) > .3
        if not m.any(): return np.zeros((s.H, s.W, 4))
        ys, xs = np.where(m)
        for _ in range(count):
            j = r.integers(len(ys)); y0 = ys[j] * 8.; y = y0 + (s.H + 10 - y0) * r.random() ** .9; x = xs[j] * 8 + r.normal() * spread * (.3 + (y - y0) / s.H) + .18 * (y - y0); i = int(r.choice(kinds)); d = lo + (hi - lo) * r.random() ** 2
            q = t.crop((i % 8 * 128, i // 8 * 128, i % 8 * 128 + 128, i // 8 * 128 + 128)); k = max(5, round(d * 128 / 96)); q = Image.fromarray(np.asarray(q)).resize((k, k), 1); b = c.crop((round(x), round(y), round(x) + k, round(y) + k)); b.alpha_composite(q); c.paste(b, (round(x), round(y)))
        return np.asarray(c).astype(float)

    def splashes(s, m, count, seed):
        """Impacts only on wet paving; size grows with the distance of the row from the wall, as on a flat ground."""
        if not m.any(): return np.zeros((s.H, s.W, 4))                              # no paving in view
        r = np.random.default_rng(seed); t = s.tex('splash_particles'); c = Image.new('RGBA', (s.W, s.H)); ys, xs = np.where(m); w = 1 / (6 + np.maximum(ys - s.cmin, 0)); j = r.choice(len(ys), count, p=w / w.sum())
        for q in j[np.argsort(ys[j])]:
            i = int(r.integers(64)); k = min(46, round(15 + .34 * max(ys[q] - s.cmin, 0))); x, y = round(xs[q] - k * .5), round(ys[q] - k * 98 / 128); g = t.crop((i % 8 * 128, i // 8 * 128, i % 8 * 128 + 128, i // 8 * 128 + 128)).resize((k, k), 1); b = c.crop((x, y, x + k, y + k)); b.alpha_composite(g); c.paste(b, (x, y))
        return np.asarray(c).astype(float)

    def frame(s, season, night=0, sky=(), snow=0, wet=0, fx=None):
        k = np.array([.34, .40, .56, 1]) if night else np.array([.86, .88, .91, 1]) if 'overcast' in sky else np.ones(4); kw = np.array([.50, .56, .70, 1]) if night else np.array([.97, .98, 1, 1]); msz = s.name.startswith('mszczonow'); of = s.occ['front']
        cut = lambda v, m: np.dstack([v[..., :3], v[..., 3:] * m]); plane = lambda p: np.dstack([s.base[..., :3], s.occ[p] * 255]) * k; im = s.sky(night, sky); P = lambda v: s.paint(im, v); cb, cf = s.rd(f'crowns_{season}_back'), s.rd(f'crowns_{season}_front')
        crowns = [cb[..., 3] / 255, cf[..., 3] / 255]; city = s.cfg.get('city'); win = lambda part=None: s.emit(im, 'windows_mask', (214, 142, 66), (255, 216, 146), (60, 135), part); sb = s.rd('snow_cover_back') if snow else None; tb, tf, gr = s.rd('trunks_back'), s.rd('trunks_front'), s.rd(f'ground_{season}')
        if not msz: P(plane('back'))
        if night and city: win(s.occ['back'] > .5)
        P(tb * k); P(cb * k)
        fg = s.cfg.get('fog', ((-40, 1.25), (60, .95), (60, .95)))
        if fx == 'fog' and 'yard' in s.cfg: yard = (s.occ['back'] > 0) & (s.y < s.cfg['yard'])[..., None]; P(cut(gr, yard) * k); gr = cut(gr, ~yard)
        if fx == 'fog': P(s.fog('fog_far', s.cmin + fg[0][0], fg[0][1], 300, 1.) * kw * (np.dstack([np.ones((s.H, s.W, 3)), 1 - .85 * np.clip((s.y - 668) / 28, 0, 1)]) if s.name == 'zyrardow-hiellego' else 1))      # the far street runs up to the bridge: fog thins towards it
        if fx == 'rain': P(s.rain('rain_fine', .8, 0, 0, 1) * kw); P(s.rain('rain_heavy', .45, 77, 40, .55) * kw)
        if fx == 'leaves': P(s.leaves(crowns, 90, 4, 8, 31, list(range(48)), 120) * k)
        if msz: P(s.base * k)
        else: P(plane('main'))
        if s.cfg.get('ridge'): P(cut(gr, s.occ['main']) * k); gr = cut(gr, of)      # turf on two planes: the far part lies under its snow and the near fog
        if s.cfg.get('far_plants'): far = (s.y < s.cfg['far_plants'])[..., None]; P(cut(gr, far) * k); gr = cut(gr, ~far)
        if snow and not msz: P(s.lit(sb, k) if night else sb * k)
        bp = 1 - np.maximum(tb[..., 3:], cb[..., 3:]) / 255. if s.cfg.get('back_plants') else 1
        if night: P(s.ls if msz else cut(s.ls, (1 - of) * bp * (1 - (sb[..., 3:] / 255. if snow else 0)))); win(s.occ['back'] <= .5 if city else bp if 'back_plants' in s.cfg else 1 - sb[..., 3:] / 255. if snow and 'snow_over_windows' in s.cfg else None)
        if snow and msz: P(s.lit(sb, k) if night else sb * k)
        if fx == 'fog': P(s.fog('fog_near', s.cmin + fg[1][0], fg[1][1], 900, .54) * kw)
        if msz: P(cut(tf, 1 - of) * k); P(cut(cf, 1 - of) * k)
        else:
            tl = s.cfg.get('tree_lamps') if night else None; near = lambda v: v * k if not tl else np.dstack([v[..., :3] * (lambda w: k[:3] * (1 - w) + w * np.array([1.15, .92, .58]))(np.clip(sum(.62 / (1 + ((s.x - x) ** 2 + (s.y - y) ** 2) / tl[-1] ** 2) ** 1.6 for x, y in tl[:-1]), 0, .85)[..., None]), v[..., 3:]])
            tr = lambda: (P(near(tf)), P(near(cf))); late = s.cfg.get('trees_front')
            if not late: tr()
            P(plane('front'))
            if night: P(cut(s.ls, of))
            if late: tr()
        P(s.lit(gr, k) if night and s.cfg.get('lit_plants') else gr * k)
        if snow: f = s.rd('snow_cover_front'); P(s.lit(f, k) if night else f * k)
        lamps = lambda: s.emit(im, 'lamps_mask', (255, 196, 110), (255, 236, 190), (60, 200))
        if wet:
            m = s.rd('wetness_mask'); w = m[..., 3:] / 255.; plants = np.maximum.reduce([gr[..., 3:], cf[..., 3:], tf[..., 3:]]) if s.cfg.get('trees_front') else np.maximum.reduce([gr[..., 3:], tb[..., 3:], cb[..., 3:]]) if s.cfg.get('back_plants') else gr[..., 3:]; clear = 1 - (np.maximum(cf[..., 3:], tf[..., 3:]) / 255. * (1 - of) if msz else plants / 255.); p = np.asarray(im).astype(float)[..., :3]; gl = (abs(m[..., :3] - [0, 120, 255]).max(2) < 4)[..., None] * w * clear
            if s.cfg.get('own_wet'): turf = (abs(m[..., :3] - [60, 170, 60]).max(2) < 4)[..., None]; ga = plants / 255. * ~turf; w = w * (1 - ga) + .5 * ga
            if night: lamps()
            p2 = np.asarray(im).astype(float)[..., :3]; dd = np.maximum(s.y - s.contact, 0); r = np.dstack([ndi.map_coordinates(ndi.gaussian_filter(p2[..., i], (7, 1.5)), [s.contact - 2 - 1.8 * dd, s.x], order=1, mode='nearest') for i in range(3)])
            g = gl * np.clip(.30 + .10 * (ndi.gaussian_filter(s.lum, 1) - ndi.gaussian_filter(s.lum, 9))[..., None] / 12, .12, .45); im = Image.fromarray(np.dstack([p * (1 - .36 * w) * (1 - g) + r * g, np.full((s.H, s.W), 255.)]).round().clip(0, 255).astype(np.uint8)); P = lambda v: s.paint(im, v)
        if wet and fx == 'rain': P(s.splashes((gl[..., 0] > .5) & (np.asarray(im)[..., 3] > 0), s.cfg.get('splashes', 330), 51) * kw * [1, 1, 1, .8])
        if night: lamps(); lg = s.rd('light_glow'); P(cut(lg, 1 - gr[..., 3:] / 255.) if s.cfg.get('glow_behind_plants') else lg)
        if fx == 'fog': P(s.fog('fog_near', s.cmin + fg[2][0], fg[2][1], 900, .54) * kw)
        if fx == 'rain': P(s.rain('rain_heavy', .62, 0, 0, .72) * kw)
        if fx == 'leaves': P(s.leaves(crowns, 75, 7, 15, 32, list(range(48)), 160) * k); P(s.leaves(crowns, 9, 18, 34, 33, list(range(48, 64)), 260) * k)
        return im.convert('RGB')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--scene', type=Path, required=True); ap.add_argument('--shared', type=Path, required=True); ap.add_argument('--out', type=Path, required=True); ap.add_argument('--presets', nargs='+', required=True); ap.add_argument('--prefix', default=''); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    for n in a.presets: Scene(a.scene, a.shared).frame(**PRESETS[n]).save(a.out / f'{a.prefix}{n}.png', optimize=True)
