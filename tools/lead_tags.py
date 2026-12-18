# sector tags per company (hand-assigned from each deal's description)
T = {
"Chainguard":"sec dev","Suborbital":"dev","Allium":"crypto dev","Taste":"ai","Swamp Club":"ai dev",
"Sourcegraph":"dev","Flock Safety":"hw sec","OpenSea":"crypto cons","Nansen":"crypto","Vitally":"saas",
"Linq":"ai dev","Tutor Intelligence":"hw ind","Pangram":"aiapp","World Mechanics":"ai hw","Formal":"sec aiapp",
"Forecast":"saas aiapp","Finoa":"crypto fin","Cobee":"saas fin","Sweep":"climate saas","Kili Technology":"ai dev",
"Duvo":"saas ind","Suprema":"aiapp","Leena AI":"aiapp saas","TRM Labs":"crypto sec","Imply":"dev",
"FOLX Health":"health cons","Demostack":"saas","Fal":"ai dev","Oolka":"fin cons","Kula Bio":"climate health",
"Spoiler Alert":"climate saas","Hier Foods":"cons","WHOOP":"cons health hw","Nomio":"cons","Cambiotics":"health",
"Alloy Enterprises":"hw climate ind","Dispatch Goods":"climate cons","Evergrow":"climate fin","Fluxnium":"climate hw",
"Zeno":"climate hw","Trajectory":"ai aiapp","Onyx Security":"sec ai","Xlue":"health ai","BioPhero":"climate health",
"Pivot Bio":"climate health","Petra":"hw ind","Proxima":"health","Emerald AI":"climate ai","TypeSafe":"ai",
"Circularity Fuels":"climate","Chord":"saas cons","Rune Labs":"health","Hosta.ai":"aiapp prop","Oxide Computer":"hw dev",
"Ever":"aiapp cons","Noetive":"ai ind","QueueGrid":"climate ai","42Crunch":"sec dev","Corelight":"sec",
"Nitricity":"climate","ev.energy":"climate","Voya Energy":"climate","ThinkLabs":"climate ai","Knock":"prop saas",
"Sealed":"prop climate","Assignar":"prop saas","Aloft":"prop","RenoFi":"prop fin","One Raven":"hw cons",
"Persona":"sec saas","Ramp":"fin saas","Pietra":"cons saas","Royal":"crypto cons","Playbook":"saas",
"NewLimit":"health","Halter":"hw climate","Onodrim Industries":"ind hw","Monaco":"aiapp saas","Stacker":"dev saas",
"Resolve":"fin","Albedo":"hw","10x Science":"health ai","Robocurve":"ai hw","Even":"health","PolyAI":"aiapp",
"Rightway":"health","Level":"fin saas","Fireflies.ai":"aiapp saas","Nox Metals":"ind","Even Healthcare":"health",
"Mariana Minerals":"climate ind","Pramaana Labs":"ai sec","Discovery Loop":"ai","Lilac Solutions":"climate",
"Enode":"climate dev","Senra Systems":"ind hw","Getmobil":"cons climate","Atana Elements":"climate ind",
"Centaur Labs":"health ai","Concreit":"fin prop","Thunder Compute":"ai dev","Fini":"aiapp","Lemon Slice":"aiapp cons",
"Wally":"cons health","Kin Health":"health","Jampack AI":"saas aiapp","WeatherPromise":"cons fin","GraphWear":"health hw",
"Swimply":"cons","Cube":"saas fin","Kana":"aiapp","Multiply":"aiapp","Hang Ten Systems":"ai","Hello Haven":"aiapp",
"Easol":"saas cons","TestGorilla":"saas","Origin":"saas","Dex":"aiapp saas","Upciti":"saas","Taika":"cons","Torch":"saas edu",
"Aifleet":"ind","Humble Robotics":"hw ind","Neuron Industries":"ai ind","0x Labs":"crypto","Liquity":"crypto fin",
"Notional Finance":"crypto fin","Pintu":"crypto fin","Doppler":"crypto","TurboFlow":"crypto fin","Fission":"crypto fin",
"Opyn":"crypto fin","Lido":"crypto","dYdX":"crypto fin","Euler":"crypto fin","Aztec":"crypto sec","Noise":"crypto cons",
"M1X Global":"crypto fin","Idler":"ai","Mavria":"ai hw","Universal Hydrogen":"climate hw","Era Software":"dev",
"1910 Genetics":"health ai","Syenta":"hw ai","Unreasonable Labs":"ai","Photon Queue":"hw","XRlabs":"health aiapp",
"Attio":"saas","Amenitiz":"saas","Graneet":"prop saas","Modern Relay":"ai dev","Aardaia":"climate ai","Grubel":"aiapp",
"Thrilling":"cons climate","Persefoni":"climate saas","Zero Homes":"prop climate","Perimeter Compute":"ai climate",
"Hello Alice":"fin saas","Payhawk":"fin saas","Spinwheel":"fin dev","Reserve Trust":"fin","KAST":"crypto fin",
"Flam":"aiapp","ClimateAi":"climate ai","Crossing Minds":"ai","Generalist":"ai hw","Mantic":"ai",
"Vanta":"sec saas","Fireblocks":"crypto sec","StarkWare":"crypto","CertiK":"crypto sec","ElevenLabs":"ai aiapp",
"Standard Intelligence":"ai","Etched":"hw ai","Corma":"sec ai","Catalyst":"fin cons","Vianai":"ai saas","Plume":"hw cons",
"Aculys Pharma":"health","Atom Learning":"edu cons","Emergent":"aiapp","Terabase Energy":"climate hw",
"Fiveable":"edu cons","Dune Analytics":"crypto dev","Reservoir":"crypto dev","Bright Moments":"crypto cons",
"Relay":"crypto","Isembard":"ind hw","Board":"cons hw","Pascal":"fin crypto","Tolan":"aiapp cons",
"Tenor":"crypto fin","Hello Clever":"fin",
}
# company region where it isn't the US (hand-assigned from each company's announced HQ).
# Anything not listed here defaults to "US" and is marked rgi (region not hand-tagged) in the build.
R = {"Europe":"Finoa|Cobee|Sweep|Kili Technology|Duvo|Suprema|Easol|TestGorilla|Dex|Upciti|Hier Foods|Payhawk|Attio|Amenitiz|Graneet|Aardaia|Grubel|Isembard|Onodrim Industries|Cambiotics|Getmobil|Enode|Forecast|PolyAI|Atom Learning|Origin"
               "|Dune Analytics|ev.energy|BioPhero|Euler|Aztec|Liquity|Modern Relay",
     "India":"Even|Oolka|Leena AI|Emergent|Even Healthcare|Flam",
     "Asia & Pacific":"Pintu|Aculys Pharma|Syenta|Hello Clever|Halter|Nansen|KAST|Assignar",
     "Canada":"Suborbital",
     "Israel":"StarkWare",
     "Africa & LatAm":"Zeno"}
# Fund HQ where it isn't the US. "Global" = a vehicle with no single home market (scored as a near match everywhere).
FUNDREGION={"balderton":"Europe","notion":"Europe","pointnine":"Europe","radical":"Canada","softbank":"Global"}
# Regions treated as next door to each other when ranking.
NEAR={("US","Canada"),("Canada","US")}
# Deals that bought tokens from a protocol/DAO treasury rather than company equity: no stage is inferred for these.
TOKEN={"Lido"}
# Region tags that rest on thin evidence and should be checked by hand (listed in DATA_PROVENANCE.md).
REGION_VERIFY={"Modern Relay":"tagged Europe only because its source is a European startup site",
  "Evergrow":"may be Israel-based; tagged US by default",
  "Onyx Security":"source is an Israeli outlet; tagged US by default",
  "42Crunch":"founded in Europe, HQ reported in the US",
  "ElevenLabs":"HQ reported in both New York and London",
  "Fireblocks":"New York HQ, Israel R&D",
  "Nomio":"source is a European outlet; tagged US by default",
  "Hosta.ai":"HQ not confirmed",
  "ThinkLabs":"source is a Canadian outlet; tagged US by default",
  "Leena AI":"HQ reported in both the US and India",
  "Emergent":"HQ reported in both the US and India"}
