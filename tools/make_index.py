"""index.html का "Study Material" भाग अपने आप बनाता है।  चलाना: python tools/make_index.py
सामग्री यहाँ से आती है:  PDF = notes/ फ़ोल्डर,  वीडियो = study-material.html,  Shorts = shorts.html
नया Short जोड़ने पर नीचे SHORT_AT में उसका पाठ लिखें (न लिखें तो वह Unit के अंत में अपनी अलग पंक्ति में आएगा)।
"""
import html, re
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parent.parent
SEM = [
 ("bsc-sem1", "B.Sc. Semester 1", "Mechanics (PHSC-01T)", {1: "वैज्ञानिक, सदिश और गति के नियम", 3: "दोलन (Oscillations)"}),
 ("bsc-sem2", "B.Sc. Semester 2", "Electricity and Magnetism (PHSC-02T)", {
   1: "सदिश विश्लेषण और स्थिरविद्युत (Vector Analysis, Electrostatics)", 2: "विभव, परावैद्युत और धारा (Potential, Dielectrics, Current)",
   3: "चुंबकत्व (Magnetism)", 4: "विद्युत-चुंबकीय प्रेरण और मैक्सवेल के समीकरण (Induction, Maxwell's Equations)"}),
 ("bsc-sem4", "B.Sc. Semester 4", "Waves and Optics (PHSC-04T)", {
   1: "दोलन और तरंगें (Oscillations, Waves)", 2: "व्यतिकरण (Interference)", 3: "विवर्तन (Diffraction)", 4: "ध्रुवण और लेज़र (Polarization, Laser)"}),
 ("bsc-sem6", "B.Sc. Semester 6", "Solid State Physics and Devices (PHSC-06T) · Semester 5 के DSE Solid State के लिए भी", {
   1: "क्रिस्टल संरचना (Crystal Structure)", 2: "अर्धचालक (Semiconductors)",
   3: "अर्धचालक युक्तियाँ (Semiconductor Devices)", 4: "ट्रांजिस्टर, प्रवर्धक और दोलित्र (Transistors, Amplifiers, Oscillators)"}),
 ("msc-sem4", "M.Sc. Semester 4", "PHY-403", {1: "अतिचालकता (Superconductivity)"}),
]
DEFAULT = "bsc-sem2"

# पाठ के दोनों नाम: "semester/पाठ": (हिंदी, English)
NAMES = {
 "bsc-sem1": {"04": ("अदिश और सदिश क्षेत्र", "Scalar and Vector Fields"), "05": ("अदिश और सदिश गुणन", "Dot and Cross Product"),
  "01": ("आर्यभट", "Aryabhata"), "02": ("वराहमिहिर", "Varahamihira"), "03": ("विक्रम साराभाई", "Vikram Sarabhai"),
  "06": ("सदिश अवकलन और प्रवणता", "Vector Derivative and Gradient"), "07": ("न्यूटन के गति के नियम", "Newton's Laws of Motion"),
  "08": ("पहला नियम स्पेशल केस नहीं", "Is the First Law a Special Case?"), "09": ("कणों का निकाय और द्रव्यमान केंद्र", "System of Particles and Centre of Mass"),
  "10": ("नियमित आकृतियों का द्रव्यमान केंद्र", "Centre of Mass of Regular Shapes"), "11": ("रैखिक संवेग का संरक्षण", "Conservation of Linear Momentum"),
  "12": ("रॉकेट की गति", "Motion of a Rocket")},
 "bsc-sem2": {"01": ("छत्तीसगढ़ के बिजलीघर", "Power Plants of Chhattisgarh"), "02": ("अपसरण और कर्ल का भौतिक अर्थ", "Physical Meaning of Divergence and Curl"),
  "03": ("रेखा, पृष्ठ और आयतन समाकलन", "Line, Surface and Volume Integrals"), "04": ("गाउस का अपसरण प्रमेय", "Gauss Divergence Theorem"),
  "05": ("स्टोक्स का प्रमेय", "Stokes' Theorem"), "05A": ("आवेश का क्वांटीकरण और कूलॉम का नियम", "Charge Quantisation and Coulomb's Law"),
  "06": ("विद्युत क्षेत्र और विद्युत फ्लक्स", "Electric Field and Electric Flux"), "06A": ("सतत आवेश वितरण के कारण विद्युत क्षेत्र", "Field of a Continuous Charge Distribution"),
  "06B": ("विद्युत द्विध्रुव के कारण विद्युत क्षेत्र", "Field of an Electric Dipole"), "07": ("गाउस का प्रमेय", "Gauss's Theorem"),
  "08": ("गाउस के प्रमेय से विद्युत क्षेत्र", "Applications of Gauss's Theorem"), "09": ("विद्युत विभव", "Electric Potential"),
  "10": ("विभव से विद्युत क्षेत्र", "Electric Field from the Potential"), "10A": ("विद्युत क्षेत्र में द्विध्रुव", "Dipole in an Electric Field"),
  "11": ("समांतर प्लेट संधारित्र", "Parallel Plate Capacitor"), "11A": ("संधारित्रों का संयोजन", "Combination of Capacitors"),
  "12": ("स्थिरविद्युत क्षेत्र में ऊर्जा घनत्व", "Energy Density in the Electrostatic Field"), "13": ("ध्रुवण और विस्थापन सदिश", "Polarisation and Displacement Vector"),
  "13A": ("ध्रुवीय और अध्रुवीय अणु", "Polar and Non-polar Molecules"), "14": ("परावैद्युत में गाउस का प्रमेय", "Gauss's Theorem in Dielectrics"),
  "15": ("परावैद्युत से भरा संधारित्र", "Dielectric-filled Capacitor"), "16": ("धारा घनत्व और सांतत्य समीकरण", "Current Density and Continuity Equation"),
  "17": ("LR और CR परिपथ में धारा की वृद्धि और क्षय", "Growth and Decay of Current in LR and CR Circuits"), "18": ("LCR परिपथ", "LCR Circuit"),
  "19": ("बायो-सावर्ट नियम", "Biot-Savart Law"), "20": ("चुंबकीय क्षेत्र का अपसरण और कर्ल", "Divergence and Curl of the Magnetic Field"),
  "21": ("चुंबकीय सदिश विभव", "Magnetic Vector Potential"), "22": ("ऐम्पियर का परिपथीय नियम", "Ampere's Circuital Law"),
  "23": ("चुंबकीय तीव्रता और प्रवृत्ति", "Magnetic Intensity, Permeability and Susceptibility"), "24": ("प्रति, अनु और लौह-चुंबकीय पदार्थ", "Dia, Para and Ferromagnetic Materials"),
  "25": ("फैराडे और लेंज़ के नियम", "Faraday's Laws and Lenz's Law"), "26": ("स्व-प्रेरकत्व और अन्योन्य प्रेरकत्व", "Self and Mutual Inductance"),
  "27": ("चुंबकीय क्षेत्र में संचित ऊर्जा", "Energy Stored in a Magnetic Field"), "28": ("विस्थापन धारा", "Displacement Current"),
  "29": ("मैक्सवेल के समीकरण", "Maxwell's Equations"), "30": ("मुक्त आकाश में तरंग समीकरण", "Wave Equation in Free Space")},
 "bsc-sem4": {"00A": ("प्रो. सी.वी. रमन का योगदान", "Contributions of Prof. C. V. Raman"), "00B": ("माध्यम में तरंग वेग और ऊर्जा", "Wave Velocity and Energy in a Medium"),
  "U1-05": ("समूह वेग और कला वेग", "Group Velocity and Phase Velocity"), "00D": ("ध्वनि प्रतिबाधा, विवर्तन व SONAR", "Acoustic Impedance, Diffraction and SONAR"),
  "01": ("सरल आवर्त गति", "Simple Harmonic Motion"), "02": ("अवमंदित दोलन", "Damped Oscillations"), "03": ("प्रणोदित दोलन", "Forced Oscillations"),
  "04": ("अनुनाद", "Resonance"), "05": ("लिसाजू की आकृतियाँ", "Lissajous Figures"), "06": ("अप्रगामी तरंगें", "Standing Waves"), "07": ("डॉप्लर प्रभाव", "Doppler Effect"),
  "08A": ("अध्यारोपण, तरंगाग्र व आयाम विभाजन", "Superposition, Division of Wavefront and Amplitude"), "08B": ("फ्रेनेल का द्विप्रिज्म", "Fresnel's Biprism"),
  "08C": ("परावर्तन पर कला परिवर्तन व स्टोक्स", "Phase Change on Reflection, Stokes' Treatment"), "13A": ("एकल झिरी फ्रॉनहोफर विवर्तन", "Single Slit Fraunhofer Diffraction"),
  "15A": ("ग्रेटिंग की विभेदन क्षमता", "Resolving Power of a Grating"), "17A": ("द्वि-अपवर्तन, निकॉल प्रिज्म व पोलरॉइड", "Double Refraction, Nicol Prism and Polaroid")},
 "bsc-sem6": {"01": ("भारत सेमीकंडक्टर मिशन", "India Semiconductor Mission"), "02": ("अक्रिस्टलीय और क्रिस्टलीय ठोस", "Amorphous and Crystalline Solids"),
  "03": ("सममिति के तत्व", "Elements of Symmetry"), "04": ("सात क्रिस्टल समुदाय और घनीय लैटिस", "Seven Crystal Systems and Cubic Lattices"),
  "05": ("क्रिस्टल तल और मिलर सूचकांक", "Crystal Planes and Miller Indices"), "06": ("X-किरण विवर्तन और लाउए समीकरण", "X-ray Diffraction and Laue Equations"),
  "07": ("ब्रैग का नियम", "Bragg's Law"), "08": ("ठोसों में आबंधन और वर्गीकरण", "Bonding in Solids and Classification"),
  "09": ("संसंजक ऊर्जा और मैडेलुंग स्थिरांक", "Cohesive Energy and Madelung Constant"), "10": ("एकविमीय एकपरमाण्विक जालक के कंपन", "Vibrations of a One-Dimensional Monatomic Lattice"),
  "11": ("ब्रिलुआँ क्षेत्र", "Brillouin Zones"), "12": ("नैज और बाह्य अर्धचालक", "Intrinsic and Extrinsic Semiconductors"), "13": ("फर्मी स्तर", "The Fermi Level"),
  "14": ("वाहकों का जनन, पुनर्संयोजन और गतिशीलता", "Generation, Recombination and Mobility of Carriers"), "15": ("अपवाह और विसरण धाराएँ", "Drift and Diffusion Currents"),
  "16": ("नैज वाहक सांद्रता", "Intrinsic Carrier Concentration"), "16A": ("हॉल प्रभाव", "Hall Effect"), "17": ("ताप और मादन के साथ फर्मी स्तर", "Variation of Fermi Level with Temperature and Doping"),
  "18": ("pn संधि: विभव प्राचीर और ह्रासी परत", "PN Junction: Potential Barrier and Depletion Width"), "19": ("अग्र और पश्च अभिनति में pn संधि", "PN Junction under Forward and Reverse Bias"),
  "20": ("संधि धारिता", "Junction Capacitance"), "21": ("ज़ेनर और टनल डायोड", "Zener and Tunnel Diodes"), "22": ("प्रकाश उत्सर्जक डायोड", "Light Emitting Diode"),
  "23": ("फोटोडायोड", "Photodiode"), "24": ("सौर सेल", "Solar Cell"), "25": ("अर्ध-तरंग दिष्टकारी", "Half-wave Rectifier"), "26": ("पूर्ण-तरंग दिष्टकारी", "Full-wave Rectifier"),
  "27": ("दिष्टकारी के फ़िल्टर", "Rectifier Filters"), "28": ("ज़ेनर वोल्टेज रेगुलेटर", "Zener Voltage Regulator"), "29": ("द्विध्रुवी संधि ट्रांजिस्टर", "Bipolar Junction Transistor"),
  "30": ("ट्रांजिस्टर के विन्यास और अभिलक्षण", "Transistor Configurations and Characteristics"), "31": ("धारा लब्धियाँ: अल्फ़ा, बीटा, गामा", "Current Gains: Alpha, Beta, Gamma"),
  "32": ("DC लोड रेखा और Q बिंदु", "DC Load Line and Q Point"), "33": ("क्षेत्र प्रभाव ट्रांजिस्टर", "Field Effect Transistor"), "34": ("h पैरामीटर और तुल्य परिपथ", "h Parameters and Equivalent Circuit"),
  "35": ("CE लघु संकेत प्रवर्धक", "CE Small Signal Amplifier"), "36": ("प्रवर्धकों के वर्ग A, B, C", "Amplifier Classes A, B, C"), "37": ("पुनर्भरण और बार्कहाउज़ेन कसौटी", "Feedback and Barkhausen Criterion"),
  "38": ("RC फेज़ शिफ्ट दोलित्र", "RC Phase Shift Oscillator"), "39": ("वीन ब्रिज दोलित्र", "Wien Bridge Oscillator"), "40": ("हार्टले दोलित्र", "Hartley Oscillator")},
 "msc-sem4": {"01": ("क्रांतिक ताप और स्थायी धारा", "Critical Temperature and Persistent Current"), "02": ("माइस्नर प्रभाव", "Meissner Effect")},
}

# Short किस पाठ में दिखे: id -> ["semester/पाठ", ...];  "~" से शुरू = अपनी अलग पंक्ति, "~" के बाद वाले पाठ के ठीक बाद
# "U1-05" जैसे syllabus वाले नाम: सूची में किस पुराने क्रम की जगह दिखें
ORDER = {"U1-05": "00C"}
SHORT_AT = {
 "MBzaFMOVqVQ": ["bsc-sem1/~", "bsc-sem4/01"], "JZatHmdd24w": ["bsc-sem1/~", "bsc-sem4/02"],
 "cWtzHG00kiE": ["bsc-sem1/~", "bsc-sem4/03"], "deg0iLvTPtE": ["bsc-sem1/~", "bsc-sem4/04"],
 "5Au8wqYgz4Y": ["bsc-sem2/01"], "v7jxealu8Fk": ["bsc-sem2/~01", "bsc-sem1/06"], "uaDyTNJjEdE": ["bsc-sem2/02"], "san-_JxijPA": ["bsc-sem2/02"],
 "_1eJBQHOXjg": ["bsc-sem2/03"], "0hElDrEZux8": ["bsc-sem2/03"], "MzDvwQmijh0": ["bsc-sem2/03"], "X_W4p6VO6jE": ["bsc-sem2/04"], "k-b3TUp0UdA": ["bsc-sem2/05"],
 "87J4hMoSmvg": ["bsc-sem2/05A"], "WKQFacetmxU": ["bsc-sem2/06A"], "CBpojF5iuFw": ["bsc-sem2/06B"], "rdiU31hMx-o": ["bsc-sem2/06"], "F_KYN_Wei30": ["bsc-sem2/07"], "M4BqhfbrWBg": ["bsc-sem2/08"], "622HL7yB7GQ": ["bsc-sem2/09"], "ig4NuUUbUBc": ["bsc-sem2/10"], "Dea52F4yeMg": ["bsc-sem2/10"], "-oEN67dKjl8": ["bsc-sem2/10A"], "BsZ6pvawmuE": ["bsc-sem2/11"], "9DA2axukGFo": ["bsc-sem2/11A"], "o_nXO-N06ng": ["bsc-sem2/12"], "ugPEcDmsJPE": ["bsc-sem2/13A"], "uRi7qlh11ow": ["bsc-sem2/13"], "UKoLLHkMWvs": ["bsc-sem2/15"], "7s8t-BTf8q0": ["bsc-sem2/14"], "JnbFA88InRE": ["bsc-sem2/16"], "xsGq0O4Ysyk": ["bsc-sem2/17"], "1ykKPuaqGyY": ["bsc-sem2/18"], "k-GeEMIzri4": ["bsc-sem2/19"], "yyt53C6N9z0": ["bsc-sem2/20"], "xtgC6nzKcso": ["bsc-sem2/20"], "06IOnSmlOSU": ["bsc-sem2/21"], "KIqY3B4NkpY": ["bsc-sem2/22"], "IWhg38ubXKU": ["bsc-sem2/23"],
 "i552QLWU-Bk": ["bsc-sem2/24"], "M_VHC2ktirU": ["bsc-sem2/24"], "MvH8AkRvgJs": ["bsc-sem2/25"], "5nzO_VEAM74": ["bsc-sem2/26"], "LqtvHEm8OsA": ["bsc-sem2/28"], "4QF7jyGsiPY": ["bsc-sem2/29"], "6QJqzj2IYGQ": ["bsc-sem2/30"], "PUPkNIzj37k": ["bsc-sem2/27"],
 "0DN3DNa9TIE": ["bsc-sem4/00A"], "otsUGEZTn6M": ["bsc-sem4/00B"], "o6iEpQU8vyU": ["bsc-sem4/00B"], "1MWzlCecP5c": ["bsc-sem4/00B"], "trnpLnquRCU": ["bsc-sem4/00B"], "K5i7mnLlQxA": ["bsc-sem4/06"], "dGsge9N107U": ["bsc-sem4/05"], "wFYVGTcnfBw": ["bsc-sem4/07"],
 "JXaWCyWhWAs": ["bsc-sem4/~08A"], "gFES8TVefH4": ["bsc-sem4/~08C"], "aX2nmDWHc90": ["bsc-sem4/~08C"], "I0mNMWPkfS8": ["bsc-sem4/~08C"], "szCtuov3ALk": ["bsc-sem4/~08C"],
 "wjrwg4C2WEU": ["bsc-sem4/~08D"], "ZFrWUzKFRmI": ["bsc-sem4/~08D"], "rb7htL6_-78": ["bsc-sem4/~13A"], "85zuGXFZQlE": ["bsc-sem4/~13A"],
 "v_XB73ygVwI": ["bsc-sem4/~16"], "ntCcsL3DWNI": ["bsc-sem4/~16"], "x5Nzwhksolg": ["bsc-sem4/~17A"], "fGOUWgHA4j8": ["bsc-sem4/~17A"], "tb6BmsvXdiI": ["bsc-sem4/~17A"],
 "inXHaDUvdVo": ["bsc-sem4/~17A"], "B9fqX53MLyA": ["bsc-sem4/~17A"], "X6P77kwoHoM": ["bsc-sem4/~18"],
 "FrpboAYdP-U": ["bsc-sem6/02"], "ScAVsX3nYKo": ["bsc-sem6/02"], "rUgXtrGr8pA": ["bsc-sem6/02"], "woZHXN9vGt8": ["bsc-sem6/03"], "LqRvCZsgmlQ": ["bsc-sem6/03"], "N6pBwIoAeQY": ["bsc-sem6/04"], "gamPHf1N6ic": ["bsc-sem6/04"], "biGhW4dI8fs": ["bsc-sem6/04"],
 "pybYENopvsM": ["bsc-sem6/05"], "KchRgPKmXXY": ["bsc-sem6/05"], "9j0nTQapzF8": ["bsc-sem6/04"], "MWgvYmK1r5I": ["bsc-sem6/04"], "hjYpOy8qlNs": ["bsc-sem6/06"],
 "F4C9I2slrqQ": ["bsc-sem6/07"], "SGCQRW4LWT0": ["bsc-sem6/~10"], "Pe01xePu3SY": ["bsc-sem6/11"],
 "GS3rrHFHddg": ["bsc-sem6/~11"], "eGYFdKM58V4": ["bsc-sem6/~11"], "TLraTGJCjJM": ["bsc-sem6/~11"], "NaOCk1ACkSA": ["bsc-sem6/16"], "KlliS-qHRlo": ["bsc-sem6/12"],
 "fAE2fsIjMPc": ["bsc-sem6/13"], "phyMr6lSO6E": ["bsc-sem6/17"], "l_lxV0U0g98": ["bsc-sem6/14"], "pGO2nFrdKoQ": ["bsc-sem6/15"], "4AJAQFb5BCU": ["bsc-sem6/16A"],
 "HQ6ECKsiJWA": ["bsc-sem6/18"], "FWwcmCB0hDk": ["bsc-sem6/19"], "P7i9eu3-PFQ": ["bsc-sem6/20"], "YhAJHvQXLTM": ["bsc-sem6/25"], "juWVUAP3-68": ["bsc-sem6/26"], "JKkteNIJ6bE": ["bsc-sem6/26"],
 "6uPMO6alnWw": ["bsc-sem6/27"],
 # जो Shorts अभी YouTube पर नहीं हैं: videos/ के अंदर file का पता -> पाठ
 "3XE7QeySq50": ["bsc-sem6/01"],
 "e4DGtW6wypw": ["bsc-sem6/11"],
 "CjUSPhWJET4": ["bsc-sem6/10"],
 "DWQIBhXwYak": ["bsc-sem6/08", "bsc-sem6/09"],
 "wmH7gW_w1D4": ["bsc-sem6/02"],
 "cUWf3AfFX-o": ["bsc-sem6/06"],
 "R8ky7n4hyAg": ["bsc-sem6/07"],
 "y8yvkPnL8dU": ["bsc-sem6/21"], "T9kr1wGvngA": ["bsc-sem6/21"],
 "hSFmmBNBgK0": ["bsc-sem6/22"],
 "dTyc48Adqbk": ["bsc-sem6/23"],
 "sDnPB-uGGFk": ["bsc-sem6/24"],
 "59ONdwb_mL0": ["bsc-sem6/28"],
 "HfiCXIjrEWI": ["bsc-sem6/29"], "6FL7C0CyyL8": ["bsc-sem6/29"],
 "0-R5of16PFE": ["bsc-sem6/30"], "0B7vlzPsMg4": ["bsc-sem6/30"],
 "5Bs4wnuoH1c": ["bsc-sem6/31"], "2-GaJq1Fx2E": ["bsc-sem6/32"],
 "_dZTLevMzcw": ["bsc-sem6/33"], "FExRdmHnnlI": ["bsc-sem6/33"],
 "v6EtpmVhB1k": ["bsc-sem6/34"], "T7SpbYvoKSc": ["bsc-sem6/34"],
 "gEbM16Kp19k": ["bsc-sem6/35"], "pYyS-_tSGnw": ["bsc-sem6/35"],
 "wDJaEYh5mUU": ["bsc-sem6/36"], "0u_LVcc2i-k": ["bsc-sem6/37"], "fDS-Q_8BRgw": ["bsc-sem6/38"],
 "2HXBZTghXHQ": ["bsc-sem6/39"], "qUchBhge29I": ["bsc-sem6/40"],
}

# बिना पाठ-संख्या वाली पुरानी हिंदी PDF किस पाठ के साथ दिखे (Sem 6)
EXTRA_AT = {
 "एकपरमाण्विक जालक कंपन एवं परिक्षेपण संबंध": "10", "भारत सेमीकंडक्टर मिशन": "01",
 "ज़ेनर डायोड एवं वोल्टेज रेगुलेटर": "28", "टनल डायोड": "~24", "प्रकाश उत्सर्जक डायोड": "22", "फ़िल्टर परिपथ": "27", "फोटोडायोड": "23", "सौर सेल": "24",
 "क्षेत्र प्रभाव ट्रांजिस्टर": "33", "द्विध्रुवी संधि ट्रांजिस्टर - रचना, कार्यप्रणाली व विन्यास": "29", "प्रवर्धकों का वर्गीकरण एवं आरसी-युग्मित प्रवर्धक": "36",
 "बार्कहाउज़ेन कसौटी एवं आरसी फेज़ शिफ्ट दोलित्र": "38", "वीन ब्रिज दोलित्र": "39", "संकर पैरामीटर एवं ट्रांजिस्टर तुल्य परिपथ": "34", "हार्टले दोलित्र": "40",
}
E_ = html.escape


def split_name(t):
    """'हिंदी (English)' -> दोनों"""
    m = re.match(r"^(.*?) \(([^()]*[A-Za-z][^()]*)\)(.*)$", t)
    return (m.group(1) + m.group(3), m.group(2)) if m else (t, "")


# ---- सामग्री इकट्ठा करना: rows[(sem, unit)][क्रम] ----
rows, stats = {}, {"video": 0, "short": 0, "note": 0, "bank": 0, "eng": 0}
def row(sem, u, key, hi=None, en=None, code=""):
    r = rows.setdefault((sem, u), {})
    if key not in r:
        n = NAMES.get(sem, {}).get(code)
        r[key] = {"code": code, "hi": n[0] if n else hi, "en": n[1] if n else en or "", "video": [], "short": [], "note": [], "bank": [], "eng": []}
    return r[key]


unit_of = {}
npdf = 0
for sem, _, _, _ in SEM:
    for f in sorted((ROOT / "notes" / sem).glob("unit*/*.pdf")):
        u, rel = int(f.parent.name[4:]), "./" + quote(f.relative_to(ROOT).as_posix())
        npdf += 1
        m = re.match(r"^(?:(\d\d[A-Z]?|U\d-\d\d[A-Z]?) )?(.*?)(?: \((नोट्स|नोट्स व प्रश्न बैंक|Notes in English)\)| - (प्रश्न बैंक|Question Bank) \([^()]*\))$", f.stem)
        if not m:
            raise SystemExit("नाम समझ नहीं आया: " + f.name)
        code, topic, kind = m.group(1), m.group(2), m.group(3) or m.group(4)
        if code:
            unit_of[sem, code] = u
            r = row(sem, u, code, *split_name(topic), code=code)
            if kind in ("Notes in English", "Question Bank"):      # English का अलग कॉलम: पहले Notes, फिर Question Bank
                r["eng"].append((rel, "Notes" if kind[0] == "N" else kind)); r["eng"].sort(key=lambda x: x[1]); stats["eng"] += 1
            elif kind == "नोट्स व प्रश्न बैंक":
                r["note"].append((rel, "नोट्स + प्रश्न बैंक")); stats["note"] += 1; stats["bank"] += 1
            else:
                k = "note" if kind == "नोट्स" else "bank"
                r[k].append((rel, kind)); stats[k] += 1
        else:
            at = EXTRA_AT[topic]
            r = row(sem, u, at + "~" + topic, topic) if at[0] == "~" else row(sem, u, at, code=at)
            r["note"].append((rel, "नोट्स" if not r["note"] else "नोट्स 2")); stats["note"] += 1

vid = (ROOT / "study-material.html").read_text(encoding="utf-8")
playlist, vsem = {}, None
for m in re.finditer(r"<h2>([BM])\.Sc\. Semester (\d)|<h3>Unit (\d):([^\n]*?playlist\?list=([\w-]+))?|<td>L-(\d\d[A-Z]?)( \(English\))?</td><td><a href=\"(https://youtu\.be/[\w-]+|\./videos/[^\"]+)\"", vid):
    if m.group(1):
        vsem = {"B": "bsc", "M": "msc"}[m.group(1)] + "-sem" + m.group(2)
    elif m.group(3):
        if m.group(5):
            playlist[vsem, int(m.group(3))] = m.group(5)
    elif vsem:
        code = m.group(6)
        rows[vsem, unit_of[vsem, code]][code]["video"].append((m.group(8), "English" if m.group(7) else "वीडियो"))
        stats["video"] += 1

s = (ROOT / "shorts.html").read_text(encoding="utf-8")
sem = u = None
for m in re.finditer(r"<h2>B\.Sc\. Semester (\d)|<h3>(?:Unit (\d)|अतिरिक्त)|<a href=\"(https://www\.youtube\.com/shorts/[\w-]{11}|\./videos/[^\"]+)\"[^>]*>(.*?)</a>", s):
    if m.group(1):
        sem = "bsc-sem" + m.group(1)
    elif not m.group(3):
        u = int(m.group(2)) if m.group(2) else u
    else:
        url, title = m.group(3), html.unescape(m.group(4))
        sid = unquote(url[len("./videos/"):]) if url.startswith("./") else url[-11:]
        stats["short"] += 1
        hi, en = split_name(title)
        for at in SHORT_AT.get(sid, [sem + "/~99"]):
            s2, code = at.split("/")
            if code[0] == "~":
                r = row(s2, u, f"{code[1:] or '99'}~{stats['short']:03d}", hi, en)
            else:
                r = rows[s2, unit_of[s2, code]][code]
            r["short"].append((url, hi))

# ---- HTML ----
def chips(kind, items):
    out = []
    for url, label in items:
        text, title = label, ""
        if kind == "short":
            text, title = ("Short" if len(items) == 1 else f"Short: {label}"), f' title="{E_(label, True)}" aria-label="Short: {E_(label, True)}"'
        out.append(f'<a class="chip {kind}" href="{url}"{title} target="_blank" rel="noopener">{E_(text)}</a>')
    return f'<span class="cell">{"".join(out)}</span>'


tabs, panels = [], []
for sem, h, sub, units in SEM:
    tabs.append(f'<button type="button" role="tab" id="tab-{sem}" aria-controls="{sem}" data-sem="{sem}">{h}</button>')
    out = [f'      <div class="sem-panel" id="{sem}" role="tabpanel" aria-labelledby="tab-{sem}">', f'        <h3 class="sem-title">{h}: {sub}</h3>']
    for un, name in units.items():
        rs = rows.get((sem, un), {})
        pl = playlist.get((sem, un))
        out.append(f'        <section class="unit" id="{sem}-u{un}">')
        out.append(f'          <h4><span>Unit {un}: {E_(name)}</span>' + (f'<a href="https://www.youtube.com/playlist?list={pl}" target="_blank" rel="noopener">YouTube playlist</a>' if pl else "") + '</h4>')
        out.append('          <div class="cols" aria-hidden="true"><span></span><span>पाठ</span><span>वीडियो</span><span>Shorts</span><span>नोट्स</span><span>प्रश्न बैंक</span><span>English</span></div>')
        out.append('          <ul class="lessons">')
        for key in sorted(rs, key=lambda k: ORDER.get(k, k).lstrip("~")):
            r = rs[key]
            c = "".join(chips(k, r[k]) for k in ("video", "short", "note", "bank", "eng"))
            en = f'<span class="en" lang="en">{E_(r["en"])}</span>' if r["en"] else ""
            out.append(f'            <li><span class="no">{r["code"]}</span><span class="topic">{E_(r["hi"])}{en}</span>{c}</li>')
        out += ['          </ul>', '        </section>']
    out.append('      </div>')
    panels.append("\n".join(out))

block = f'''<!-- STUDY:START (tools/make_index.py यह भाग बनाता है; हाथ से न बदलें) -->
    <section id="study" class="card study" lang="hi">
      <h2>Study Material: वीडियो, Shorts, नोट्स और प्रश्न बैंक</h2>
      <p>हर पाठ की पूरी सामग्री एक ही पंक्ति में है। अपना semester चुनिए, या विषय का नाम लिखकर खोजिए। नए पाठ हर हफ्ते जुड़ते हैं।</p>
      <ul class="totals">
        <li class="video"><strong>{stats["video"]}</strong> वीडियो</li>
        <li class="short"><strong>{stats["short"]}</strong> Shorts</li>
        <li class="note"><strong>{stats["note"]}</strong> नोट्स (PDF)</li>
        <li class="bank"><strong>{stats["bank"]}</strong> प्रश्न बैंक (PDF)</li>
        <li class="en-pdf"><strong>{stats["eng"]}</strong> English PDF</li>
      </ul>
      <div class="study-tools">
        <div class="tabs" role="tablist" aria-label="Semester">{"".join(tabs)}</div>
        <input type="search" id="q" placeholder="विषय खोजें, जैसे: गाउस, diode" aria-label="विषय खोजें">
      </div>
      <p id="q-none" class="none" hidden>इस नाम का कोई पाठ नहीं मिला। हिंदी या English का दूसरा शब्द लिखकर देखिए।</p>
{chr(10).join(panels)}
      <p class="also">B.Sc. Semester 3 और 5, तथा M.Sc. Semester 1 और 3 की सामग्री आगे जोड़ी जाएगी।</p>
    </section>
    <!-- STUDY:END -->'''

p = ROOT / "index.html"
t = p.read_text(encoding="utf-8")
t, n = re.subn(r"<!-- STUDY:START.*?<!-- STUDY:END -->", lambda _: block, t, flags=re.S)
assert n == 1, "index.html में STUDY के निशान नहीं मिले"
p.write_text(t, encoding="utf-8", newline="\n")
miss = [k for k in NAMES for c in NAMES[k] if (k, c) not in unit_of]
print("index.html:", stats, "PDF", npdf, "| बिना PDF वाले नाम:", miss)
