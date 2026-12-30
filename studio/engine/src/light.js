// Light presets. Colours are linear RGB intensities. sun az/el in degrees (az 0 = from +z / behind the camera, + = from +x).
export const PRESETS={
  day:{az:48,el:40,sun:[2.85,2.42,1.82],sky:[.52,.70,1.05],gnd:[.42,.36,.25],fill:[.46,.43,.40],rim:[.55,.62,.75],fog:[.80,1.05,1.36],fogSun:[1.6,1.4,1.1],fogD:.0022,fogH:.006,
    zen:[.10,.38,1.10],mid:[.36,.82,1.50],hor:[1.05,1.32,1.60],cloud:[2.5,2.4,2.25],cloudSh:[1.0,1.15,1.42],cover:.50,sunGlow:[2.0,1.6,1.1],exp:.45,lamp:0,win:.12,stars:0,soft:1.3,bloom:.5,
    grade:{lift:[.004,.006,.016],gain:[1.03,1.0,.95],sat:1.02,con:1.10}},
  golden:{az:64,el:19,sun:[3.5,2.0,.90],sky:[.40,.44,.70],gnd:[.46,.32,.21],fill:[.54,.44,.40],rim:[1.25,.72,.34],fog:[.92,.62,.42],fogSun:[2.0,1.05,.45],fogD:.0045,fogH:.012,
    zen:[.16,.34,.84],mid:[.84,.80,1.0],hor:[2.4,1.40,.72],cloud:[3.2,1.85,1.1],cloudSh:[.90,.68,.86],cover:.50,sunGlow:[3.0,1.5,.5],exp:.37,lamp:.6,win:.7,stars:0,soft:1.8,bloom:.8,
    grade:{lift:[.012,.004,.014],gain:[1.05,.99,.90],sat:1.10,con:1.10}},
  dusk:{az:-62,el:15,sun:[2.0,.98,.46],sky:[.27,.38,.72],gnd:[.27,.23,.27],fill:[.50,.44,.46],rim:[1.35,.74,.46],fog:[.24,.27,.46],fogSun:[1.2,.62,.40],fogD:.0055,fogH:.014,
    zen:[.03,.085,.30],mid:[.12,.21,.52],hor:[1.35,.66,.42],cloud:[1.15,.60,.52],cloudSh:[.13,.17,.36],cover:.55,sunGlow:[1.9,.8,.3],exp:.585,lamp:1.1,win:1.35,stars:.35,soft:2.0,bloom:.9,
    grade:{lift:[.012,.014,.030],gain:[1.02,.99,.99],sat:1.05,con:1.09}},
  night:{az:-38,el:44,sun:[.42,.62,1.18],sky:[.085,.145,.36],gnd:[.045,.06,.12],fill:[.17,.19,.28],rim:[.35,.62,1.25],fog:[.035,.075,.20],fogSun:[.10,.18,.38],fogD:.0065,fogH:.012,
    zen:[.004,.012,.055],mid:[.012,.035,.13],hor:[.05,.11,.27],cloud:[.09,.15,.31],cloudSh:[.012,.026,.08],cover:.46,sunGlow:[.2,.3,.5],exp:.62,lamp:1.15,win:1.3,stars:1,soft:1.6,bloom:1.15,
    grade:{lift:[.002,.004,.016],gain:[.98,.99,1.06],sat:1.10,con:1.12}},
};
import {NPRESETS} from './nine.js';
Object.assign(PRESETS,NPRESETS);
import {JPRESETS} from './jars.js';
Object.assign(PRESETS,JPRESETS);
import {NOONLIGHT} from './noon.js';
Object.assign(PRESETS,NOONLIGHT);
