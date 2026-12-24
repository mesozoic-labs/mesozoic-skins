from base import *
import json
def add():
    T=json.load(open(ROOT+'work/trackway_1CA.json'))
    C='trackway 1CA (El Castellar, Spain), holotype trackway of Deltapodus ibericus; stegosaur, species unknown; feet 0.44 m long'
    how='read by me off the published map (Supplementary Fig. S1, scale bar 124 px = 1 m); my points drawn over the map lie on the prints'
    f=lambda k:T[k]
    def q(id,what,k,unit,nd=2,note=''):
        v=f(k); m(id,what,round(v[0],nd),unit,C,'castanera2024','Supplementary Fig. S1','measured',how,'sd %.*f, range %.*f to %.*f, n %d. %s'%(nd,v[1],nd,v[2],nd,v[3],v[4],note))
    q('track1CA_stride','stride (same foot, print to print)','stride','m')
    q('track1CA_pace','pace (left foot to right foot)','pace','m')
    q('track1CA_pace_angle','pace angulation of the feet','pace_angle','deg',0)
    q('track1CA_foot_beside','centre of the foot print beside the midline of the trackway','foot_beside','m',3,'so 0.51 m between left and right row')
    q('track1CA_foot_turn','feet turned out from the direction of travel','foot_turned_out','deg',0,'the paper gives about 35 deg for hands and feet')
    q('track1CA_hand_beside','centre of the hand print beside the midline','hand_beside','m',3,'so 0.71 m between the rows: hands WIDER than feet')
    q('track1CA_hand_ahead','hand print ahead of the foot print of its set, along the path','hand_ahead','m',2,'printed Dm-p1 0.36 to 0.51 m')
    q('track1CA_hand_out','hand print farther out than the foot print of its set','hand_out','m',2)
    m('track1CA_inner','inner trackway width',[0.05,0.23],'m',C,'castanera2024','text and Table','measured')
    m('track1CA_foot','foot print length x width, mean; range of lengths','0.44 x 0.30; 0.40 to 0.54','m',C,'castanera2024','text and Table','measured')
    m('track1CA_hand','hand print length x width','0.13 to 0.20 x 0.20 to 0.38','m',C,'castanera2024','text and Table','measured')
    m('track1CA_speed','speed (Alexander formula, hip height = 6 x foot width)',0.76,'m/s',C,'castanera2024','text: 2.74 km/h','estimated','computed in the paper; I get 0.78 from my stride','hip then 1.8 m, stride 0.83 of the hip height, Froude number 0.033')
    m('track1CA_scaled','the same trackway scaled to a hip height of 1.47 m','stride 1.24 m; feet 0.42 m apart; hands 0.58 m apart; hand 0.30 m ahead of the foot','m','NHMUK PV R36730 (scaled)','castanera2024','my scaling of the numbers above','estimated','factor 1.47/1.8 (paper: hip = 6 x foot width). With hip = 5.3 x foot width (ratio of the sole estimated for this skeleton) the trackway animal was 1.58 m high at the hip and stride/hip is 0.95')
    A='trackways AG3-T1 and T2 (Aguilar del Alfambra, Spain), Deltapodus ibericus, small animals'
    m('trackAG3_T1','T1: foot print; stride; pace angulation; hip height; speed','0.20 x 0.13 m; 0.90 to 0.91 m; 95 to 115 deg; 0.78 m; 0.89 m/s','',A,'castanera2024','Supplementary Table S3','measured','printed (hip = 6 x foot width and speed are computed in the paper)','stride 1.17 of the hip height, Froude 0.104 (computed by me)')
    m('trackAG3_T2','T2: foot print; stride; hip height; speed','0.20 x 0.14 m; 0.90 to 0.92 m; 0.84 m; 0.83 m/s','',A,'castanera2024','Supplementary Table S3','measured','printed','stride 1.10 of the hip height, Froude 0.084 (computed by me)')
    m('trackAG3_dm','hand print to foot print of the same set',[0.12,0.20],'m',A,'castanera2024','Supplementary Table S3','measured')
    m('trackSkye','trackway cf. Deltapodus: hand 10 x 15 cm, foot 17 x 12 cm; pace; stride; width of the angulation pattern; hip; speed','about 60 cm; about 52 cm; about 49 cm; 68 to 72 cm; 0.40 m/s','','cf. Deltapodus, Brothers Point, Skye','depolo2020','Table and text','measured','printed','stride 0.74 of the hip height, Froude about 0.023; the printed pace is longer than the stride, which is only possible in a very wide trackway (pace angulation 51.7 deg)')
    m('phase_from_tracks','same-side hand lands after the foot, share of a stride',0.23,'share of a stride',C,'castanera2024','computed from the map','estimated','P = (d + S - W + (foot landing distance ahead of the hip - hand landing distance ahead of the shoulder)) / S with d = 0.37 m hand ahead of foot, S = 1.50 m stride, W = hip-shoulder distance of a 1.8 m high animal (1.43 to 1.63 m)','0.19 to 0.32 for W 1.63 to 1.43 m; the formula has several solutions one stride apart, this is the only one with a lateral sequence')
    m('stride_scatter','real walking is uneven: stride sd 11 %, side position of the feet sd 8.5 cm, turn-out sd 12 deg','11; 8.5; 12','%; cm; deg',C,'castanera2024','Supplementary Fig. S1','measured',how)
    m('hands_wider_ratio','hands stand farther from the midline than feet by the factor',1.38,'x',C,'castanera2024','computed from the two rows above','measured','0.355 / 0.257')
    st('gauge','Stegosaur trackways are narrow for the feet and wider for the hands: foot centres 0.51 m, hand centres 0.71 m apart in an animal of 1.8 m hip height; the inner edges of the feet almost reach the midline (inner width 0.05 to 0.23 m).','map and table of trackway 1CA','castanera2024','measured')
    st('turn-out','Hands and feet point outward by about 25 to 35 deg in trackway 1CA.','map and text','castanera2024','measured')
    st('hoof prints','At most two hoofed fingers mark in stegosaur hand prints; the hand print is a crescent or an oval wider than long, the foot print is triangular with three short blunt toes and a long heel area.','Senter 2010; Castanera et al. 2024; Mateus et al. 2011','senter2010','measured')
    st('predicted trackway','Maidment and Barrett (2012, Fig. 3d) predict hands just ahead of and slightly INSIDE the feet for stegosaurs; the measured trackway 1CA has the hands 0.11 m farther OUT.','their Fig. 3d looked at; my map reading',"maidment_barrett2012",'measured')
    src('castanera2024','Castanera D, Mampel L, Cobos A. 2024. The complexity of tracking stegosaurs and their gregarious behavior. Scientific Reports 14: 14833','10.1038/s41598-024-64298-9','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11222438/fullTextXML and /supplementaryFiles','full text',ROOT+'papers/castanera2024_tracks/','CC BY 4.0')
    src('depolo2020','dePolo PE et al. 2020. Novel track morphotypes from new tracksites indicate increased Middle Jurassic dinosaur diversity on the Isle of Skye, Scotland. PLOS ONE 15: e0229640','10.1371/journal.pone.0229640','https://journals.plos.org','full text',ROOT+'papers/depolo2020_skye/','CC BY 4.0')
    src('senter2010','Senter P. 2010. Evidence for a sauropod-like metacarpal configuration in stegosaurian dinosaurs. Acta Palaeontologica Polonica 55: 427-432','10.4202/app.2009.1105','https://www.app.pan.pl/archive/published/app55/app20091105.pdf','full text',ROOT+'papers/senter2010/','free to read (Acta Palaeontologica Polonica)')
    src('maidment_barrett2012','Maidment SCR, Barrett PM. 2012. Does morphological convergence imply functional similarity? A test using the evolution of quadrupedalism in ornithischian dinosaurs. Proceedings of the Royal Society B 279: 3765-3771','10.1098/rspb.2012.1040','https://pmc.ncbi.nlm.nih.gov/articles/PMC3415913/','full text',ROOT+'papers/maidment_barrett2012/','publisher copyright (The Royal Society); private reading only')
    keys=('n','side','beside','length','turned_out','hand_beside','hand_ahead','hand_out')
    m('track1CA_table','print by print: number on the map, side, distance of the foot print beside the midline, foot length, turn-out; hand print beside the midline, ahead of the foot print, farther out than it',[[ (round(a[k],2) if isinstance(a.get(k),float) else a.get(k)) for k in keys] for a in T['prints']],'m, deg',C,'castanera2024','Supplementary Fig. S1','measured',how,'columns: '+', '.join(keys))
