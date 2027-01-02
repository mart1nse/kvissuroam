// (first: it watches every canvas the game paints, for the graphics being lost in the background)
import { createRichFlip, herePose } from './richflip.js';
import { GAVE_WAY, highBad, highFrame, highPicked } from './highword.js';
import { NEW_IPHONE, IPHONE, IOS, OWN_PROCESS, goPage } from './iphone.js';
import { gfxLoss } from './gfxloss.js';
import { EARLY, watchEarly } from './early.js';
import { LIGHTER, PAGES, wholeLook } from './lighter.js';
import './race/forget.js';   // (before the lap lists are read: a car gone live starts clean in this browser)
import { carKtx2 } from './cars/models/glbbody.js';
import { PLANTED } from './world/plantings.js';
import * as THREE from 'three';
import { loadWorldData, SURFACE } from './world/data.js';
import { createSky, createEnvironment, createLights, FOG_COLOR, sunDirection, sunTo } from './world/sky.js';
import { skyLast } from './world/backdrop.js';
import { createShadowCache } from './shadowcache.js';
import { withEvenDepth } from './evendepth.js';
import { createSunBox, sunWinLines } from './sunbox.js';
import { OWN_SLOPES, shadowRead } from './shadowread.js';
import { LOW, LOW_AT, LOW_COL, LOW_SAT, LOW_GLSL } from './lowcloud.js';
import { createCloudPass } from './cloudvol.js';
import { MIST_LIGHT } from './world/mistlight.js';
import { createSkyClouds } from './world/skyclouds.js';
import { createLook, DOF, builtK } from './look.js';
import { createPlainUniforms } from './uniformcache.js';
import { letTextsGo } from './shadertexts.js';
import { LEAVES, LIT } from './wetalpha.js';
import { ROOM, ROOMS } from './world/rooms.js';
import { createTemporal, sharperPictures, CARS as MOVERS } from './temporal.js';
import { pattern, turned, still as unturned } from './pattern.js';
import { LED_LOOK } from './fogblack.js';
import { createSkyline } from './skyline.js';
import { createReflect, carFacing, CAR_FACING, envFade, ENV_FADE, CAR_LIFT, CAR_ROAD, CAR_DAPPLE } from './reflect.js';
import { glassMirror, GLASS, GLASS_MORE, GLASS_OTHER } from './glass.js';
import { ALONG, WALL_ALONG, wallsAlong } from './world/alongwall.js';
import { createWaterMirror } from './world/watermirror.js';
import { lightShadow } from './cars/carshadow.js';
import { lightCar, CAR_LIGHT } from './cars/carlight.js';
import { lampsHere } from './cars/lampbase.js';
import { LAMPS, POOLS_NEAR, lampsPut } from './world/lightrays.js';
import { stepPut } from './world/footstep.js';
import { createTerrain, SHEEN, SHEEN_RICH, DAPPLE, DAMP, WOOD, GREEN, SHORE, DRY_CAP, FINE, RAIN, lightGround, rainPut, dryPut, NOISE } from './world/terrain.js';
import { BLADE_TONE, GRASS_FX, PIECE_FX, WHOLE_FX } from './world/rpl/grassfx.js';
import { jobs } from './jobs.js';
import { pastel, installPastel } from './world/pastel.js';
import { layUnderLeaves } from './world/leaftop.js';
import { createHitches, outside } from './hitches.js';
import { createCardFrames, SENT as CARD_SENT, FIRST as CARD_FIRST, SHADOW as CARD_SHADOW, WATER as CARD_WATER, SIZE as CARD_SIZE, LEVEL as CARD_LEVEL, START as CARD_START } from './cardframes.js';
import { createHold } from './hold.js';
import { drawn, learnFrom, sentAhead } from './cardfree.js';
import { createDynres, cardLate } from './dynres.js';
import { sizedBy } from './sized.js';
import { createStrain } from './strain.js';
import { createWholeFrame, keptWhole } from './wholeframe.js';
import { createCardTrust, keptRead } from './cardtrust.js';
import { createEvenClock } from './evenclock.js';
import { createSpotSharp } from './spotsharp.js';
import { createCool } from './cool.js';
import { createWeigh, weighPanel } from './weigh.js';
import { createHighPace } from './highpace.js';
import { createPace } from './pace.js';
import { skinLog } from './world/houseskin.js';
import { warm as warmer } from './warm.js';
import { flying } from './flying.js';
import { createWalks, walksFile, walksList } from './world/hml/walks.js';
import { createBuildings, createTrees, realTreeKit, updateTrees, treeShadowBox, setTreeDistance, setTreeSpeed, treesFlat, createLowObjects, createWater, WATER_GAIN, useMirror, createEdgeGrid, setOldTown, setTownLooks, setFacades } from './world/scenery.js';
import { CARS, CAR_ORDER as CAR_ORDER_ALL, CAR_GROUPS as CAR_GROUPS_ALL, FIN_CARS, carHidden } from './cars/specs.js';
import { createTyreNag } from './race/tyrenag.js';
import { driftTrail, holdOf } from './race/driftscore.js';
import { TRACK as LAP_JSON } from './race/circuit.js';
import { dimsOf } from './race/raplalimits.js';
import { STEALTH } from './net/stealth.js';
import { createGarage } from './garage.js';
import { createCar, stepCar, resetCar, standUp, speedKmh, shiftGear, stickShift, setDonutHelp, setDonutSpin, setDonutAwd, setTurnIn, setInward, setLaunch } from './cars/physics.js';
import { sweepTyres } from './cars/tyrewall.js';
import { buildPlaceholder } from './cars/placeholder.js';
import { settleWheels, settleShare } from './cars/suspension.js';
import { createInput } from './input.js';
import { createPads, buttonName } from './controls/pads.js';
import { createSetup } from './controls/setup.js';
import { createAudio } from './audio.js';
import { createHornGate } from './net/hornrules.js';
import { updateShelters } from './world/shelter.js';
import { updateFences } from './world/breakfence.js';
import { createHud, tyreIcon } from './hud.js';
import { createStreetPhotos } from './world/streetphotos.js';
import { createRoadMarkings } from './world/roads.js';
import { buildDeckBodies } from './world/decks.js';
import { createWalls, stoneWallsReady } from './world/walls.js';
import { createProps } from './world/props.js';
import { thinProps, handZones } from './world/propspacing.js';
import { createParked } from './world/parked.js';
import { setFrontPacking } from './world/packfront.js';
import { levelsGone, setCardOnly } from './world/cardonly.js';
import { createFarPlace, setFarPlaces } from './world/farplace.js';
import { kitFile } from './world/blenderkit.js';
import { askWallGrain } from './world/prn/wallgrain.js';
import { kerbPictures } from './race/kerblook.js';
import { forged } from './world/forge.js';
import { createBusStops, busStopProps, busStopClear, busStopHolds, loadBusStops, STOPS } from './world/busstops.js';
import { adsReady, extraPosters } from './world/adverts.js';
import { skipHidden, onePass, onePassOf, haze } from './still.js';
import { createDrawOrder } from './draworder.js';
import { createOcclusion } from './occlude.js';
import { createSpeedCut, TREE_CUT, SMALL_CUT, COARSE_CUT } from './speedcut.js';
import { createCalmIn } from './calmin.js';
import { createSigns } from './world/signs.js';
import { createFuelStations } from './world/fuel.js';
import { createStores } from './world/stores.js';
import { createSkidMarks } from './skidmarks.js';
import { COVER } from './world/tln/coverfile.js';
import { createGroundTone } from './world/groundtone.js';
import { createCarShade } from './cars/carshade.js';
import { PAVE_FILM, STONE_3D, stoneAt, stoneDepth } from './world/stone3d.js';
import { FEET } from './world/feet.js';
import { LOWLIGHT, lowLightOn, lowLightUpdate } from './world/lowlight.js';
import { crownStreets } from './world/crown.js';
import { settFeel, settFeelStart } from './world/settfeel.js';
import { TREE_PIC, MOVING_PIC, TREE_SHADE } from './world/treeshade.js';
import { HOUSES } from './world/housecells.js';
import { createSmoke } from './smoke.js';
import { createPlumes } from './cars/plumes.js';
import { createRocketUi } from './rocketui.js';
import { bonnetView, fixBonnet, dropBonnet } from './cars/bonnet.js';
import { refillTank } from './cars/thrust.js';
import { createBigMap } from './bigmap.js';
import { createIntro, droneShots } from './intro.js';
import { createPhoneTextures } from './world/phonetex.js';
import { slots as startSlots, pick as pickSlot, BAYS } from './race/startslots.js';
import { createStartLane, courseWay } from './race/startlane.js';
import { createStartGates, beforeLine } from './race/gatezone.js';
import { createRace, createTrack, snapRoadsToTrack, levelTrackShoulders, escapeHtml, fmtTime } from './race/race.js';
import { createMultiplayer } from './net/multiplayer.js';
import { setCarPlate } from './cars/plate.js';
import { viewDist, rearShift } from './cars/viewdist.js';
import { createPeople, ME_COLOUR } from './net/people.js';
import { createKudos } from './kudos.js';
import { createCarLike } from './carlike.js';
import { createKudoNote } from './kudonote.js';
import { createRecNote } from './recnote.js';
import { createFullNote } from './fullnote.js';
import { createBoard } from './race/board.js';
import { TRACK_ICON, DRAG_MARK, DRAG_CARDS, DRIFT_ICON, AHVRX_MODEL } from './race/trackpick.js';
import { rattleAt, rattleInfo } from './race/rattle.js';
import { carry as carryOnTop } from './cars/tops.js';
import { pickFromHistory, searchDry, dryLevel, roofLevel } from './respawn.js';
import { createQuality, createGpuTimer, createLag, weakDesktop } from './quality.js';
import { GPU, CHIP, firstRung, rateOf } from './chips.js';
import { createStartWeigh, fitRung } from './startweigh.js';
import { createAfter, createOwed, room as buildRoom, keep as buildKeep } from './buildroom.js';
import { createSaver } from './saver.js';
import { TOUCH, touchChoice } from './touch.js';
import { TURNED } from './turn.js';
import { touchTaps, SCROLLS } from './taps.js';
import { stats } from './stats.js';
import { watchFresh } from './fresh.js';
import { createAdViews } from './adviews.js';
import { createRaceMode } from './race/racemode.js';
import { FIN_U as VELO_FIN_U, toXZ as veloXZ, where as veloWhere, onOval as veloOval, se as veloSe, IN as VELO_IN, OUT as VELO_OUT } from './race/velorules.js';
import { VELO_RACE } from './race/veloline.js';
import { createDragCall } from './race/dragcall.js';
import { createDragHist } from './race/draghist.js';
import { raceOn, raceGid } from './race/racelive.js';
import { COURSE as DRAG_COURSE } from './race/dragcourse.js';
import { setUnrutted } from './world/roadtex.js';
import { setPaintScale } from './world/paintscale.js';
import { createSpectate } from './spectate.js';
import { createSideCam } from './sidecam.js';
import { createDrone, T0 as SCENE_T0 } from './drone.js';
import { longLens, asSeen, lensMist, lensMistAt } from './longlens.js';
import { createProbe } from './scenic.js';
import { createCarCams } from './carcams.js';
import { createIdlePark, alwaysJudged, REST_S } from './idlepark.js';
import { createRecorder } from './race/replay.js';
import { lineAll, LINE_VELO } from './race/laplines.js';
import { createOneTab } from './onetab.js';
import { keyListHtml } from './keylist.js';
import './kofi.js';                       // the Ko-fi link in the garage (only with ?off=100 for now)
import { CROWNS, TREE_LOOK } from './world/realtrees.js';
import { LEAN, DRIVE_IN, LAP_BLEND, GARAGE_MAP, ATTACHED, EE_MORE, LEAF_EDGE, RONGU, TARTU, TALLINN, PARNU, RAPLA, HML, HEL, RIGA, BORN_NEW, VANTAA, VANAMOISA, RICH_LOOK, RICH_TARTU, RICH_TALLINN, RICH_TOWN, PLAIN_KEY, PLAIN_WHY, OLD_CHIP, CITY, OTHERS, NAMES, TITLE, TLN_FLAG, FIN_FLAG, CAR_SHADE, BUILT_UP, CALM_SHADOW, GROUND_FEET, PRN_PREVIEW, RPL_PREVIEW, TLN_PREVIEW, TOWN_PREVIEW, TOWN_FINE, TOWN_GREEN, TOWN_DIR, TOOME_PREVIEW, TAPA, goCity, DATA, api, countryOf, COUNTRY_NAMES, COUNTRY_TITLE, CITIES, CITY_BAR, NEW_SKY, NORTH, SKY_KEPT, NEW_TREES, NEW_RAYS, HEL_PREVIEW, NEW_PREVIEW } from './city.js';
import { JOIN, PORTAL, portalLine, townSpots } from './world/attached.js';
import { firstLand, landLine } from './citybar.js';
let cityRow = null;              // (the driving screen's city row for a country, once two countries have cities: landRow)
import { kindProbes, addKindProbe } from './warmkinds.js';
import { askFrontRooms } from './world/frontrooms.js';
import { createCareful, notDrawn } from './careful.js';
import { createFirstDraws } from './firstdraw.js';
import { createGroupCull } from './groupcull.js';
import { CAR_KINDS, carKindProbes } from './cars/carkinds.js';
import { TRACK_WOODS, loadTrackWoods, createTrackWoods } from './world/trackwoods.js';
import { floorFx } from './world/rpl/woodfloor.js';
import { createRaplaMotes } from './world/rpl/motes.js';
import { createGroundMist } from './world/groundmist.js';
import { createSunRays } from './world/sunrays.js';
import { createRaplaSplash } from './world/rpl/splash.js';
import { roomLight, roomLightHook, roomLightFrame } from './cars/roomlight.js';
import { carWetShader, createCarWet } from './cars/carwet.js';
import { carAOShader, CAR_AO, carAOLow, carAOKind, bakeCarAO, carAOBox, carAOFrame } from './cars/carao.js';
import { SM_RULES } from './race/smrules.js';
import { AUDRU_RX } from './race/rxrules.js';
import { TAPA_PRACTICE } from './race/tapapractice.js';
import { VANTAA_PRACTICE } from './race/vantaapractice.js';
import { VANAMOISA_PRACTICE } from './race/vanamoisapractice.js';
import { parts } from './cities/parts.js';

// (what two cities have, in both their files: the rallycross's timed lap, Pärnu's and Rapla's; the places made in Blender,
// Tallinn's and Rapla's)
const { createRemaster, createClearShade, createPave, createMarks, createQuays, createHelRails, createHelStations, createRigaRiver, createRigaLines, createHelLines, createTlnLines, tramsNear, createTramTunnel, tramTreeMoves, createNature, roadWearWorld, createRoadWear, roadWorn, hallsWorld, hallsClear, createHalls, createStadiumTower } = parts[CITY];
// (Tartu's own file has it since the Vanamõisa ringrada)
const { createRxLap } = TAPA ? parts.tapa : parts[CITY];
const { createTapaCross, tapaWorld, TAPA_SPOT } = parts.tapa;
// (a second timed track by itself in a corner of its city's map, out of sight of the first: Tapa's autocross, Vantaa's kart track, the Vanamõisa ringrada)
const RX_FAR = TAPA || VANTAA || VANAMOISA;
// The hand-made places of the city this page is in (src/cities/: each city's in a file of its own, loaded by src/start.js
// before this file, so a page does not carry the other four cities' code). A new place gets its line there and its name here.
// On another city's page these are undefined: they are only ever asked under that city's own flag (TARTU, TALLINN ...).
const {
  createJanese, rowsFile, tartuPlacesWorld, createTartuPlaces, bareEdges, createAksi, aksiProps, createKarkna, createPootsmani, pootsmaniProps, pootsmaniWalls, createPootsmani12, pootsmani12Walls, createAngerja,
  angerjaWalls, createRaekoda, raekodaVectors, raekodaWalls, createKuuni, kuuniWalls, kuuniProps, kuuniVectors, kuuniSigns, createKuperjanovi, kuperjanoviWalls, createPepleri,
  pepleriWalls, pepleriProps, pepleriVectors, createKaubamaja, createWinbaum, winbaumClear, createKeskus, keskusWalls, keskusProps, createKeskusTee,
  keskusTeeVectors, createOrident, oridentWalls, createDelta, deltaWalls, createMalls, mallsWalls, mallsClear, createKvissentaliTee, kvissentaliProps, kvissentaliWalls, createSireli, sireliWalls, createCoop,
  coopWalls, coopProps, coopClear, coopSignSkip, createJaaaeg, jaaaegWalls, jaaaegProps, createDiscGolf, createJaneseMaja, janeseVectors, janeseWalls, createArhitekti,
  arhitektiWalls, arhitektiProps, arhitektiVectors, createElva, elvaWalls, elvaVectors, createVanemuise, vanemuiseWalls, createPepleriVanemuise, pepleriVanemuiseWalls,
  createKorvekula, korveWalls, korveRoads, raadiRoads, raadiClear, raadiClearing, createKorvekula2, korve2Walls, createRiia, riiaWalls, riiaVectors, createTeatripark,
  teatriparkVectors, createKontserdimaja, kontserdimajaWalls, kontserdimajaVectors, levelKontserdimaja, createKorvekula3, korve3Walls, createKorvekula4, korve4Walls,
  createHariduse10, haridus10Walls, haridus10Props, createKatoliku, katolikuWalls, katolikuVectors, createKatoliku2, katoliku2Walls, createVeskiFronts, veskiFrontsWalls,
  createNoela, noelaWalls, createRaadi, raadiWalls, createRaadi2, raadi2Walls, createRaadi3, raadi3Walls, createRaadi4, raadi4Walls, createLounakeskus, lounakeskusWalls,
  createLounakeskus2, lounakeskus2Walls, createLounakeskus3, lounakeskus3Walls, createLounakeskus4, lounakeskus4Walls, createLounakeskus5, lounakeskus5Walls, createTuru,
  turuWalls, createTuru2, turu2Walls, createTuru3, turu3Walls, createTuru4, turu4Walls, turu4SignSkip, createTuru5, turu5Walls, createUlikooli, ulikooliWalls,
  ulikooliClear, ulikooliProps, ulikooliSignSkip, createUlikooli2, ulikooli2Walls, ulikooli2Props, createUlikooli3, ulikooli3Walls, ulikooli3Props, createUlikooli4,
  ulikooli4Walls, createUlikooli5, ulikooli5Walls, createNarva, narvaWalls, narvaClear, createNarva2, narva2Walls, createNarva3, narva3Walls, createNarva4, narva4Walls,
  createNarva5, narva5Walls, createNarva6, narva6Walls, createNarva7, narva7Walls, createAovere, aovereWalls, createAovere2, aovere2Walls, createAovere3, aovere3Walls,
  createAoverePaint, aoverePaintVectors, aovereClear, createRehetare, rehetareWalls, createRattasepa, rattasepaWalls, createUlikooliPaint, ulikooliPaintVectors,
  createUlenurmePaint, ulenurmePaintVectors, createTuru6, turu6Walls, createAstelpaju, astelpajuWalls, createLaiFronts, laiFrontsWalls, laiGap, createKvissentali2,
  kvissentali2Walls, createArukula, arukulaWalls, arukulaSignSkip, createLennujaam, lennujaamWalls, createErm, ermWalls, createErmJump, jumpText, createErmMark,
  createJumpBoard, JUMP_SHOW_S, createKaupmehe, kaupmeheWalls, kaupmeheSignSkip, createRaadiManor, raadiManorWalls, createVaksali, vaksaliWalls, createLennuakadeemia,
  lennuakadeemiaWalls, createUlenurme, createUlenurmeKonsum, ulenurmeKonsumWalls, createRoad3, road3PaintVectors, createKaluri, kaluriProps, kaluriClear, kaluriVectors,
  createRaadiPark, raadiParkTrees, raadiParkProps, createRaadiStart, raadiStartProps, raadiStartClear, raadiStartVectors, createIsaJaPoeg, createRiia2, riia2Walls,
  createRiia3, riia3Walls, riia3Clear, createRiia4, riia4Walls, createRiia5, riia5Walls, createRiia6, riia6Walls, createRiia7, createKuperjanovi2, kuperjanovi2Walls,
  createRavila, ravilaWalls, ravilaClear, createRavila2, ravila2Walls, createRavila3, ravila3Walls, lounaPaintVectors, turuPaintVectors, narvaPaintVectors, mandelWalls,
  mandelProps, mandelSignSkip, veskiEndWalls, veskiEndProps, kroonuaiaWalls, kroonuaiaProps, kroonuaiaClear, kroonuaiaRoads, jakobiLaiWalls, jakobiLaiVectors, veskiRoads,
  emajoeVectors, levelEmajoeWall, laiVectors, uueturuVectors, uueturuWalls, playtechWalls, valliWalls, valliStreetWalls, valliStreetProps, baeriStreetWalls,
  baeriStreetProps, tartuSpots,
  // (their laps, runs and what stands along them)
  createVanamoisa, vanamoisaWorld, VANAMOISA_RX, createTrackside, clearProps, extraProps, createTrackKerbs, pavedPatches, cornerOverPaint, junctionOverPaint, createStage, onStage, stageStart, stageGravel, createToomeLine, createVabadusLights,
} = parts.tartu;
// (a city's drag strip: Tartu's at Ülenurme, Helsinki's at Malmi)
const { createDrag, createDragStrip, createDragWear, createDragLive, DRAG_MID, DRAG_FRAME, DRAG_FINISH, bindDragBanner, dragCam, dragPlan, dragCheck, dragPack, dragUnpack } = parts[CITY];
const {
  createTowerLap, createTowerBoard, piritaVectors, piritaPropsFor, createPirita, lukatiDeck, piritaKeskusWalls, piritaSildWalls, piritaSildWorld, centreVectors,
  centreLines, inOldTown, LANDMARKS, centreBushes, centreFacades, facadeIn, createCentreMarks, createCityWalls, raeplatsWalls, raeplatsClear, createRaeplats,
  remasterWalls, gatesWalls, createGates, toompeaWalls, createToompea, castleWalls, castleProps, createCastle, kiekWalls, createKiek,
  toomkirikWalls, createToomkirik, margareetaWalls, createMargareeta, createKadriorg, createKadripalace, kadripalaceWalls, lapBeside, kadriClear, kadriVectors,
  kadriWallHide, createVabaduse, vabaClear, vabaWallHide, kumuWalls, createKumu, lennusadamWalls, lennusadamClear, createLennusadam, patareiWalls, patareiClear,
  createPatarei, iglaClear, createIglupark, noblessnerWalls, noblessnerClear, createNoblessner, createMarinas, velodroomWalls, oldRampWall, createVelodroom, veloStart,
  veloLink, veloDrive, noblessnerFrontWalls, createNoblessnerFronts, lauluvaljakWalls, createLauluvaljak, lauluWallHide, teletornWalls, createTeletorn,
  piritaKloosterWalls, createPiritaKlooster, linnahallWalls, createLinnahall, roccaWalls, createRocca, olevisteWalls, createOleviste, nigulisteWalls, createNiguliste,
  TLN_SPOTS, peetriKopliWalls, peetriKopliProps, peetriKopliSkip, createPeetriKopli, laikeWalls, createLaike, airportWalls, airportClear, createAirport, fkVectors,
  fkWalls, createFkKart, rkVectors, rkWalls, createRoccaKeskus, klVectors, klWalls, createKopliLiinid, ukVectors, ukWalls, createUlemisteKeskus, t1Walls,
  createUlemisteT1, hbWalls, createHaabersti, krVectors, krWalls, createKristiineKeskus, nommeWalls, nommeDeck, createNommeTurg, selverWalls, createSelver, lpVectors,
  createLinnahallPark, createLinnahallGate, aroundWalls, createLinnahallAround, createVegtind, fyClear, fyVectors, createFerries, estoniaPstWalls, createEstoniaPst, ravalaWalls, createRavala, kangaWalls,
  createKanga, liivalaiaWalls, createLiivalaia, tpVectors, tpClear, tpProps, createTartuPronksi, ptVectors, ptProps, createPiritaTee, pfLoad, pfVectors, pfProps, tmLoad,
  tmVectors, tmsClear, tmsProps, createTartuMntSide, peetriRowWalls, createPeetriRow, pkVectors, pkProps, createPikakari, kdVectors, kdWalls, createKadaka,
  peetriSouthWalls, createPeetriSouth, peetriEastWalls, createPeetriEast, peetriNorthWalls, createPeetriNorth, peetriSelverWalls, createPeetriSelver, fahleWalls,
  createFahle, createSikupilli, createJarvevana, lgWalls, createLaagriKart, pyVectors,
  // (their laps, runs and what stands along them)
  createVeloLap, createPenaltyLoop,
} = parts.tallinn;
const {
  bindAudruAds, parnuSpots, createAudru, beachWalls, createBeach, sandClear, mudWalls, createMudBaths, mudClear, oldTownWalls, createOldTown, centreWalls, createCentre,
  riverWalls, createRiver, ruutliWalls, createRuutli, akadeemiaWalls, createAkadeemia, kuningaWalls, createKuninga, lounaWalls, createLounaTn, nikolaiWalls,
  createNikolai, lounaEastWalls, createLounaEast, supeluseWalls, createSupeluse, prnMarksWorld, createPrnMarks, puhavaimuWalls, createPuhavaimu, prnRaekodaWalls, createPrnRaekoda, tammsaareWorld,
  createTammsaare, ruutliEastWalls, createRuutliEast, haiglaWalls, createHaigla, riiaMntWorld, createRiiaMnt, papsaareWorld, createPapsaare, portArturWalls,
  createPortArtur, prnLaiWalls, createPrnLai, createVillas, placesWalls, createPlaces, createKuursaal, sildDeck, sildClear, createSild, raamaWalls, createRaama,
  raamaDeck, createRaamaSild, papiniiduDeck, papiniiduVectors, places2Walls, createPlaces2, createRoadFronts, audruPitsWalls, createAudruPits, createAudruPaddock,
  createAudruEntry, AUDRU_HOME, AUDRU_SLOTS, audruApron, createAudruHome, rxVectors, rxWorld, createRallycross, audruLaneVectors,
} = parts.parnu;
const {
  raplaSpots, RAPLA_HOME, createRaplaHome, createRaplaKart, raplaWorld, createRaplaUndergrowth, createSupermoto, smWorld, smOwn, smNear, raplaTownWorld, createRaplaTown,
  raplaRoadProps, raplaRoadClear,
} = parts.rapla;
const {
  createHmlTown, createKerbWalks, createHouseParts, ahvenistoWorld, ahvenistoSpots, createAhvenisto, stadiumLock, hmlPlacesWorld, createHmlPlaces,
  AHVRX_RX, createTracks,
} = parts.hameenlinna;
const { helsinkiWorld, helsinkiSpots, createThunder, bindThunderAds, createMetro, createSkywheel, createTunnels, createVantaa, vantaaWorld, VANTAA_RX, VANTAA_LAP, kartLock, createRaketti } = parts.helsinki;
const { rigaWorld, rigaSpots, createBikernieki, BIKRX_RX, BIKRX_LAP, BIKRX_LAPS, bikRxWay, createBikRxHalo, createSpeedHalo, createSpeedway, createBetween } = parts.riga;
// (the track 'rx' of this page's city: the Audru rallycross in Pärnu, the SUPERMOTO gravel lap in Rapla, src/race/smrules.js,
// Tapa's autocross on a Tallinn page that has the town, src/race/taparules.js, Ahvenisto's rallycross beside its circuit,
// src/race/ahvrxrules.js, Biķernieki's inside and over its circuit, src/race/bikrxrules.js)
const RX_RULES = RAPLA ? SM_RULES : HML ? AHVRX_RX : RIGA ? BIKRX_RX : TAPA ? parts.tapa.TAPA_RX : VANTAA ? VANTAA_RX : VANAMOISA ? VANAMOISA_RX : AUDRU_RX;
const RX_PRACTICE = (TAPA && TAPA_PRACTICE) || (VANTAA && VANTAA_PRACTICE) || (VANAMOISA && VANAMOISA_PRACTICE);       // (Tapa's autocross, Vantaa's kart track and the Vanamõisa ringrada, practice tracks for now: src/race/tapapractice.js, vantaapractice.js, vanamoisapractice.js)
const { spawnPose: rxSpawn, inBox: rxBox, nearSpawn: rxNear, where: rxWhere, P: RX_P, CPS: RX_CPS } = RX_RULES;

// Tallinn (?tln=1, src/city.js): none of Tartu's hand-built places, its trackside and kerbs along Toomemägi, its parked
// cars or its bus stops are made there. Each is this stand-in, which takes any call or property and gives itself back
// (no rows to iterate, 0 as a number), so the code that drives them each frame needs no test of the city.
const NOOP = new Proxy(function () {}, {
  get: (_, k) => (k === Symbol.toPrimitive ? () => 0 : k === Symbol.iterator ? function* () {} : k === 'then' ? undefined : NOOP),
  apply: () => NOOP,
  set: () => true,
});
const hand = (make) => (TARTU ? make : () => NOOP);
if (!TARTU) document.body.classList.add(PARNU ? 'prn' : RAPLA ? 'rpl' : HML ? 'hml' : HEL ? 'hel' : RIGA ? 'riga' : 'tln');       // (Tallinn's own still picture behind the phones' menu: style.css)

const $ = (s) => document.querySelector(s);
// (a laptop whose screen can be touched is a computer since 24 Dec 2026, unless it is folded into a tablet or its owner says so: src/touch.js)
const isTouch = TOUCH;
// (a computer, a tablet with Windows too: isTouch is a phone's setup, not a phone)
const COMPUTER = !IOS && !/Android|Mobi/i.test(navigator.userAgent);
// (where 60 pictures a second come before the frame's sharpness: a computer since 24 Dec 2026, an iPhone and an iPad since 26 Dec, whose screen
// has nothing between 60 and 30; an Android phone keeps its detail instead, Martin 19 Dec 2026: src/pace.js, src/dynres.js)
const SIXTY = COMPUTER || IOS;
// iPhones and iPads, and phones that say they have under 6 GB: every browser on an iPhone reloads the page when it holds
// too much, at a limit nobody is told (what is done for them: the lap hold further down, tightRest, and the lines below)
const tightPhone = isTouch && (/iPhone|iPod|iPad/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1)
  || (navigator.deviceMemory > 0 && navigator.deviceMemory < 6));
// An older iPhone, or another phone of under 6 GB, no tablet: what need not be held at its small screen's size is not (24 Dec
// 2026, Martin: "review the start as well, the chrome crashe issues on iPhone 13": 40 of a week's 86 iPhone pages that died on
// screen were an iPhone 13's size in Chrome, most of them in their first minute and on the lowest level, which has nothing
// left to give up). ?smallphone=0 as other phones, 1 on any touch screen.
const smallPhone = isTouch && !/[?&]smallphone=0/.test(location.search) && (/[?&]smallphone=1/.test(location.search) || (tightPhone && !NEW_IPHONE && Math.min(screen.width, screen.height) < 700));
if (/[?&]vp=/.test(location.search)) import('./vpcheck.js').then((m) => m.vpCheck());   // rulers to see what a phone cuts off
document.body.classList.toggle('touch', isTouch);
const params = new URLSearchParams(location.search);
if (!TARTU && params.get('pastel') !== '0') installPastel(THREE);    // the places' paint in pastel (?pastel=0: as painted), src/world/pastel.js
layUnderLeaves(THREE);                       // what lies on the ground takes the trees' shade as the ground does, src/world/leaftop.js

const quality = isTouch
  ? { pixelRatio: Math.min(devicePixelRatio, 1.5), shadow: 1024, terrainStride: 2, tileRadius: 380, treeDetail: 0, treeShadows: false, thinTrees: true, anisotropy: 4, far: 2600, loadRadius: 520, xTiles: false, roadTex: 512 }
  : { pixelRatio: Math.min(devicePixelRatio, 2), shadow: 2048, terrainStride: 1, tileRadius: 560, treeDetail: 1, treeShadows: true, thinTrees: false, anisotropy: 8, far: 5200, loadRadius: 1000, xTiles: true };
// A tight phone (Martin, 11 Dec 2026: the iPhone 13 again, "in Tartu driving around, I think it was in ERM and then
// respawned in city center and it crashed. however it seems to be happening in quite a bit of different places") gets
// sharp ground to 300 m, not 380, and its house fronts painted at 0.45 (see setPaintScale below): on its screen the two
// look the same (pictures side by side at the lap's start and on Vallikraavi), and tools/phone-jump-memory.cjs, an iPhone
// 13 driven through the centre, out to the ERM and back with H, read 650 MB through the centre where it was 737, and
// 570 after H where it was 649. A real iPhone holds more than that count (other players' cars, the browser's own
// copies of photos), by how much is not known, so the room is given everywhere.
// (?tiler=380: the sharp ground's reach in metres, for comparing; ?paint=0.6)
if (params.has('tiler')) quality.tileRadius = +params.get('tiler') || quality.tileRadius;
else if (tightPhone) quality.tileRadius = EARLY ? 200 : 300;            // (EARLY: the last page died in its first minute, src/early.js)
// realistic trees; ?trees=old brings back the simple shapes
quality.realTrees = params.get('trees') !== 'old';
quality.treePics = +params.get('treepics') || (smallPhone ? 0.5 : 1);      // (each way: PX in src/world/realtrees.js)
if (params.get('donut') === '1') { setDonutHelp(true); console.info('donut helper on (?donut=1)'); }
if (params.get('donutspin') === '0') { setDonutSpin(false); console.info('donuts of rear-driven cars straighten as before (?donutspin=0)'); }
if (params.get('donutawd') === '0') { setDonutAwd(false); console.info('donuts of four-wheel-drive cars straighten as before (?donutawd=0)'); }
if (params.get('turnin') === 'normal') { setTurnIn('normal'); console.info('old fixed steering into a slide (?turnin=normal)'); }
if (params.get('inward') === '0') { setInward(false); console.info('held steering stops at the grip limit (?inward=0)'); }
// cars with an engine start like manuals (clutch drop); ?launch=0 brings back the torque converter,
// ?launch=<rpm> or ?launch=idle change the start. (?slip=1, every car's clutch kept slipping, is gone: Martin
// 26 Nov, it made an M3 about 0.27 s quicker to the first 100 m off the stage's start.)
if (params.get('launch') === '0') { setLaunch(false); console.info('torque converter starts (?launch=0)'); }
else if (params.has('launch')) {
  const l = params.get('launch'), rpm = l === 'idle' ? 0 : +l > 1000 ? +l : null;
  setLaunch(true, rpm);
  console.info(`manual starts: ${rpm === 0 ? 'from idle' : `clutch dropped at ${rpm ?? 'a third of the redline'} rpm`}`);
}
// the top the graphics quality may climb to on this device (src/quality.js steps down from it when the frame rate drops)
const gfxCaps = { dpr: quality.pixelRatio, shadow: quality.shadow, trees: quality.treeDetail > 0 ? 150 : 70, load: quality.loadRadius, far: quality.far };
const lockedLow = params.get('q') === 'low';
if (lockedLow) Object.assign(quality, { pixelRatio: 1, shadow: 0, terrainStride: 2, treeDetail: 0, treeShadows: false, thinTrees: true, loadRadius: 420 });
// a browser drawing without the graphics card (hardware acceleration off: often the case in Brave
// reports) starts at the bottom of the ladder, without edge smoothing, and says how to fix it
const gpu = GPU;               // (asked in src/chips.js, before the city's own rules in src/city.js)
if (gpu.software) console.warn('WebGL is running in software, without the graphics card:', gpu.renderer || '(renderer hidden)');

// Extra low for old computers (Martin's ThinkPad T440s of 2013, 21 Nov 2026: 18 FPS on the lowest level,
// half of each frame the browser preparing the picture and half the graphics chip drawing it). What can
// only be chosen before the game is built: the phones' ground (a 4 m grid instead of 2 m: the ground was
// over half of all triangles), ground squares loaded less far, thinner far trees, smaller road pictures,
// and no edge smoothing. A desktop gets it when the browser says it is weak, when graphics are set to
// LOW, or when auto graphics spent the last visit on the two lowest levels (the mark is taken away once a
// drive holds full sharpness, so a computer that was only busy gets the full game back). ?xlow tries it
// anywhere, ?xlow=0 turns it off. The auto levels still work on top of it.
const XLOW = 'kvissuroam.xlow';
const stored = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
// (26 Nov 2026: the crash guard took a second window of the game on screen for a page that had died, and each
// start beside one put a desktop two levels lower, down to the bottom with extra low and light mode: Martin's
// Mac. Fixed in src/quality.js. Once, a desktop's cap, steady level and extra low mark from before are dropped:
// auto finds its level again within a minute, and a desktop that really is slow gets them back the same way.)
if (!isTouch && !navigator.webdriver && !stored('kvissuroam.guard2')) {
  try {
    if (stored('kvissuroam.gfxCap2')) for (const k of ['kvissuroam.gfxCap2', 'kvissuroam.gfxAuto3', XLOW]) localStorage.removeItem(k);
    localStorage.setItem('kvissuroam.guard2', '1');
  } catch {}
}
// (28 Nov 2026: an Android mark left only in the browser's store with little script memory is no longer taken for
// a crash, see src/quality.js. Once, an Android phone's cap from before is dropped: most of them came from such
// false alarms. The steady level stays, auto climbs from it a rung per 30 s, and a phone that really runs out of
// memory reloads in its own tab and is capped again.)
if (isTouch && /Android/.test(navigator.userAgent) && !navigator.webdriver && !stored('kvissuroam.guard3')) {
  try { localStorage.removeItem('kvissuroam.gfxCap2'); localStorage.setItem('kvissuroam.guard3', '1'); } catch {}
}
// (18 Dec 2026: the same once more, after the rule of src/quality.js that an Android mark counts only when it was
// written under 90 s before the next start: Martin's Xiaomi had been kept at 3 of 8 by marks Android left behind.)
if (isTouch && /Android/.test(navigator.userAgent) && !navigator.webdriver && !stored('kvissuroam.guard4')) {
  try { localStorage.removeItem('kvissuroam.gfxCap2'); localStorage.setItem('kvissuroam.guard4', '1'); } catch {}
}
// One game tab online at a time (src/onetab.js; Martin 26 Nov: "you are online in another tab, continue here?"). A
// tab opened while another plays asks YOU'RE PLAYING IN ANOTHER TAB · CONTINUE HERE before it loads anything, and the
// tab it is taken from goes to the garage and offline and draws nothing (standAside, below), with the same question.
// (?onetab=0 for trying two at once; never with ?off=100)
let tabAside = false;
const oneTab = createOneTab({ on: !STEALTH && params.get('onetab') !== '0', onLost: () => standAside() });
// (while aside, keys do nothing but Enter or Space, which is CONTINUE HERE: Esc in the garage would drive off)
for (const ev of ['keydown', 'keyup']) {
  addEventListener(ev, (e) => {
    if (!tabAside) return;
    e.stopImmediatePropagation();
    if (ev === 'keydown' && !e.repeat && (e.code === 'Enter' || e.code === 'NumpadEnter' || e.code === 'Space')) { e.preventDefault(); continueHere(true); }
  }, true);
}
// The game open in two tabs or windows at once that do not share that rule (Martin 26 Nov: "perhaps show that game is
// open in another tab"): both draw on the same graphics card and share the processor, which a player feels as
// stutter. Each page says hello on a channel only its own site hears, the others answer, and a page that hears of
// such a one says so. A page that keeps to one tab online answers 'here2', which pages from before it ignore: 'here'
// comes from a page of an older version, or one without the rule (?off=100, no Web Locks), online beside this one.
let otherTab = false;
const tellOtherTab = () => { if (otherTab) return; otherTab = true; try { hud?.toast('LINNARING IS OPEN IN ANOTHER TAB OR WINDOW TOO: CLOSE ONE FOR SMOOTH PLAY', 7000); } catch { /* (before the screen is made: said once it is) */ } };
try {
  const tabs = new BroadcastChannel('linnaring-tabs');
  tabs.onmessage = (e) => {
    if (e.data === 'hello') tabs.postMessage(oneTab.on ? 'here2' : 'here');
    if (e.data === 'here' || (!oneTab.on && (e.data === 'hello' || e.data === 'here2'))) tellOtherTab();
  };
  tabs.postMessage('hello');
} catch { /* no BroadcastChannel: say nothing */ }
// (a page asked to think it has such a chip, `?chip=`, takes that chip's page also where the drawing is done in software: a test machine's, tools/freeze-profile.cjs `laptop`)
const chipGpu = CHIP ? { ...gpu, software: false } : gpu;
// (HIGH picked by hand has the whole game, not the light setups below: src/highword.js)
const highSaid = !isTouch && !PLAIN_WHY && !gpu.software && stored('kvissuroam.gfx') === 'high';
const xlow = isTouch || params.get('xlow') === '0' ? '' : params.has('xlow') ? 'asked for with ?xlow'
  : highSaid || (navigator.webdriver && !CHIP) ? '' : weakDesktop(chipGpu) || (stored('kvissuroam.gfx') === 'low' ? 'graphics set low' : stored(XLOW) ? 'slow last time' : PLAIN_WHY === OLD_CHIP ? OLD_CHIP : '');
if (xlow) {
  Object.assign(quality, { terrainStride: 2, tileRadius: 380, treeShadows: false, thinTrees: true, anisotropy: 4, xTiles: false, roadTex: 512 });
  console.info('Extra low (simple ground, no edge smoothing):', xlow);
}

const canvas = $('#view');
// (?aatest: edge smoothing also when drawn in software, for test pictures: tools/ghost-fade-shots.mjs)
// No 3D graphics to be had (Martin's Android, 30 Nov 2026: after the graphics had been lost in the background, Chrome
// refused the site WebGL and the page stood at LOADING 0% under the copy of the garage it came from): the loading
// screen says so, with TRY AGAIN (index.html __loadFail), and the page goes no further.
// On a computer that is mostly after its graphics card stopped under the page (19 Dec 2026, an older laptop after the
// richer look came to Tartu and Tallinn): a reload does not bring them back, a restart of the browser does, and the page
// after it starts with the plain look (src/city.js PLAIN_WHY).
const markPlain = (why) => { if (isTouch || params.has('rich') || navigator.webdriver) return; try { if (!localStorage.getItem(PLAIN_KEY)) localStorage.setItem(PLAIN_KEY, why); } catch { /* not kept */ } };
const noGraphics = () => {
  if ($('#laststop')) return;
  markPlain('3D graphics refused');
  // (Chrome refuses them to a site that lost them twice, and for a time only: a phone's page looks again and opens by itself, src/gfxloss.js)
  window.__loadFail?.(isTouch
    ? 'The browser has turned 3D graphics off for this page for now. Leave it open: it tries again by itself in some two minutes, a little lighter each time. Quicker: close the browser fully (swipe it away) and open LINNARING again.'
    : 'The browser has turned 3D graphics off for this page. Close the browser fully (every window) and open it again: LINNARING then starts with a lighter look. If that does not help, check that hardware acceleration is on in the browser\'s settings.');
  const say = document.createElement('p');
  say.id = 'laststop'; say.className = 'small'; say.style.cssText = 'margin:6px 0 0;max-width:94vw;font-size:10px;line-height:1.3;letter-spacing:.03em;text-transform:none;opacity:.8';
  say.textContent = gfxLoss.lastStop();
  $('#loadmsg').after(say);         // (over the button: under it a phone's browser bar cut it off, 25 Dec 2026)
  if (isTouch) gfxLoss.whenBack();
};
if (PLAIN_WHY) console.info(LEAN ? 'The look\'s light form on this computer:' : 'Plain look (no richer look on this computer):', PLAIN_WHY);
if (gpu.software) markPlain('graphics card not in use');
if (!gpu.webgl) noGraphics();
let renderer;
// The picture's finish, a soft glow and a colour grade in one pass over the screen (src/look.js): tried in Rapla
// (Martin, 14 Dec 2026), ?look=0 without, ?look=1 in any city.
// (?rich=0: a Rapla page without any of the richer look tried there, for comparing: the finish, the place's haze, the
// fuller crowns in src/world/realtrees.js, the undergrowth in src/world/rpl/undergrowth.js)
// (and a Pärnu page with ?rich=1: the Audru circuit's trial of it, src/city.js RICH_LOOK)
const RICH = RICH_LOOK;
// (and Tartu's trial, ?rich=1 on a Tartu page, src/city.js RICH_TARTU: the light part of the look alone, the finish, the
// place's haze, the sky's clouds and warmth and the fog's own values, which cost no memory and no drawing; the mirror,
// the damp, the gloss, the dust and the rest stay the tracks')
// (and Tallinn's the same, ?rich=1 on a Tallinn page, src/city.js RICH_TALLINN: Tartu's look with Tartu's values)
const LIGHT_LOOK = RICH || RICH_TOWN;
const LOOK = params.get('look') === '1' || (LIGHT_LOOK && params.get('look') !== '0');
const wantAA = (!isTouch && !gpu.software && !xlow) || params.has('aatest');
try {
  // (under the picture's finish the frame is drawn into a picture of its own, which has the edge smoothing: src/look.js)
  // (nor has the canvas depths of its own then, 4 bytes a pixel that nothing reads and a phone's card writes out every frame; `?canvasdepth=1` with. src/look.js `bare` draws the scene
  // where the finish cannot be made)
  renderer = withEvenDepth(() => new THREE.WebGLRenderer({ canvas, antialias: wantAA && !LOOK, powerPreference: 'high-performance', depth: !LOOK || params.get('canvasdepth') === '1' || params.get('photos') === '1' }));
  // (three.js asks each new program for its error texts before its first use: three questions the browser answers only when it is through with all that was asked before, 140 to 170 times a
  // start. A program that fails is seen here, in testing. `?shadercheck=1` anywhere)
  renderer.debug.checkShaderErrors = import.meta.env.DEV || params.has('shadercheck');
  // (a `flat` value is a triangle's last corner's by WebGL's rule, and an iPhone's and a Mac's card knows the first alone: the browser there wrote the triangles of every recipe house and
  // Blender part anew before each drawing. Ours are the same at either corner, so it may take the first. tools/flat-corner-test.mjs; `?firstcorner=0` the last)
  if (params.get('firstcorner') !== '0') { const first = renderer.getContext().getExtension('WEBGL_provoking_vertex'); first?.provokingVertexWEBGL(first.FIRST_VERTEX_CONVENTION_WEBGL); }
  if (!renderer.debug.checkShaderErrors) letTextsGo(renderer.getContext());
} catch (err) { noGraphics(); throw err; }
carKtx2(renderer, !isTouch);                       // (the car bodies' packed pictures: src/cars/models/glbbody.js)
// samples of the picture's edge smoothing, 0 without (asked now, with the picture itself still the place drawn to):
// how a see-through ghost car is drawn, see setFade in net/multiplayer.js
const aaSamples = (() => { try { const gl = renderer.getContext(); return LOOK && BUILT_UP ? 0 : LOOK ? (wantAA ? Math.min(4, gl.getParameter(gl.MAX_SAMPLES) | 0) : 0) : gl.getContextAttributes()?.antialias ? gl.getParameter(gl.SAMPLES) | 0 : 0; } catch { return 0; } })();
CAR_KINDS.samples = aaSamples;     // (what a see-through car is drawn by: src/cars/carkinds.js)
// pictures of queued work go to the graphics card one by one (on phones as their small copy: see phonetex.js)
let sentNow = 0;                 // pictures sent that way since the last frame's building began
let carSent = 0;                 // (and a step of another player's car, or of what stands ahead: `cardStep`)
let warmerOut = 0;               // frames in a row the warmer was left out after a long step of the queue (a phone hurried: see frame)
// (not one that was thrown away while it waited for its turn, a ground photo the car has left behind: its page's copy is gone, and what went was empty.
// Seen on an office laptop's drive through Tartu, 27 Dec 2026)
const sendTex = (tex) => { if (levelsGone(tex) && !warmer.onCard(tex)) return; sentNow++; shrinker?.texture(tex); renderer.initTexture(tex); };
jobs.setUploader(sendTex, renderer);
// Another player's car on its way to the graphics card, before it is first drawn (Martin 2026-11-25, 85 to 95
// online: "some stutters every now and then" on a desktop whose frame times read fine). A kind of car's pictures
// went up one a frame already, but its model did not: the 4 to 13 MB of a car's pieces were all sent in the frame
// that first drew a car of that kind whole, each kind once, whenever such a car first came near. Now a step a
// frame, taken by the frame itself after the queued work (not in a frame where that sent a picture, and the
// warmer then sends none of its own): one picture, or about CARD_MB of the model's buffers, sent by drawing them
// into a picture of one pixel (three.js sends a buffer when it first draws with it, wherever that is).
const CARD_MB = 1.5;
// (a list's bytes, one that steps by four too, `bytes3` in src/world/cardonly.js: those were left for the first drawing at
// the start and at a jump, 22 Dec 2026)
function listBytes(a) { return (a?.isInterleavedBufferAttribute ? a.data.array : a?.array)?.byteLength || 0; }
const cardQueue = [];
let cardRT = null, cardMesh = null, cardCam = null, cardWait = 0;
// One buffer of a model (a piece's corners, its normals, its triangle list ...) to the graphics card: three.js
// keeps a buffer by the attribute it came from, so sent here through a stand-in piece that borrows it, the real
// piece finds it there when it is first drawn. `pos`: the piece's corners (a piece cannot be drawn without).
// Nothing is drawn for it and no picture is begun (27 Dec 2026; `?senddraw=1` as before): it was a triangle into a picture of one pixel each, three or four a frame on a
// phone while a street comes in, and such a card (Apple's, most phones') starts and ends a pass for each, and builds a program anew for a new sort of list, all for a
// triangle nobody sees. three.js hands every list of a shape over as it goes through the scene, whether its material shows or not; the list of triangles goes in the drawing itself, of none of them.
const SEND_DRAW = params.get('senddraw') === '1';
// `of`: the shape the list is of, or the piece of copies whose places or colours it is: src/cardfree.js
function sendBuffer(pos, name, attr, index, of) {
  if (!cardRT) {
    cardRT = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false });
    cardMesh = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ fog: false, toneMapped: false }));
    cardMesh.frustumCulled = false;
    // (one triangle of it is drawn: the whole buffer is sent all the same, and the card has nothing to work out)
    cardMesh.geometry.setDrawRange(0, SEND_DRAW ? 3 : 0);
    cardMesh.geometry.boundingSphere = new THREE.Sphere();
    cardCam = new THREE.Camera();
  }
  const g = cardMesh.geometry;
  for (const k of Object.keys(g.attributes)) g.deleteAttribute(k);
  g.setAttribute('position', pos);
  if (name && name !== 'position') g.setAttribute(name, attr);
  g.setIndex(index || null);
  const was = renderer.getRenderTarget(), auto = renderer.shadowMap.autoUpdate, clears = renderer.autoClear;
  renderer.shadowMap.autoUpdate = false;
  if (!SEND_DRAW) { renderer.autoClear = false; cardMesh.material.visible = !!index; }
  try { renderer.setRenderTarget(cardRT); renderer.render(cardMesh, cardCam); learnFrom(g, renderer); sentAhead(of); }
  finally {
    renderer.setRenderTarget(was); renderer.shadowMap.autoUpdate = auto; renderer.autoClear = clears;
    // (let go of the borrowed buffers: the stand-in is never disposed, which would free them on the card)
    for (const k of Object.keys(g.attributes)) g.deleteAttribute(k);
    g.setIndex(null);
  }
}
function toCard(obj) {
  return new Promise((done) => cardQueue.push((function* () {
    try {
      const texs = new Set(), geos = new Set();
      const shown = (o) => { for (let q = o; q && q !== obj.parent; q = q.parent) if (!q.visible) return false; return true; };
      obj.traverse((o) => {
        if (!o.isMesh || !shown(o)) return;          // (not the modelled body under a scanned one: it is never drawn)
        for (const m of [o.material].flat()) for (const v of Object.values(m || {})) if (v?.isTexture) texs.add(v);
        if (o.geometry?.attributes?.position) geos.add(o.geometry);
      });
      // (a phone that let the kind go meanwhile, dropCarModel, has freed all this: nothing more of it is sent)
      // (through sendTex: on a phone the picture's small copy, as everywhere else. Sent as it was, a scanned body's
      // 2048 px picture went up whole, 4 megapixels in one frame, and was then found by the phones' picture
      // shrinker in the scene, freed on the card and sent a second time, small, in the middle of a drawing: each
      // kind of scanned car once, as its first driver came near; 29 Nov 2026, an iPhone at the lap's start)
      for (const t of texs) { if (obj.userData.dropped) return; sendTex(t); yield (t.image?.width || 0) * (t.image?.height || 0) || 1; }
      let n = 0;
      const size = listBytes;
      for (const g of geos) {
        const pos = g.attributes.position;
        for (const [k, a] of [...Object.entries(g.attributes), ['', g.index]]) {
          if (!a) continue;
          if (obj.userData.dropped) return;
          // (a buffer that would take the step past CARD_MB starts the next frame's)
          if (n > 0 && n + size(a) > CARD_MB * 1048576) { n = 0; yield 4e5; }
          if (k) sendBuffer(pos, k, a, null, g); else sendBuffer(pos, '', null, a, g);
          n += size(a);
        }
      }
    } catch (err) { console.warn(err); } finally { done(); }
  })()));
}
// one step; gives the pixels (or 1) it sent, 0 with nothing waiting
function cardStep() {
  while (cardQueue.length) {
    const r = cardQueue[0].next();
    if (!r.done) return r.value;
    cardQueue.shift();
  }
  return 0;
}
// A phone draws the frame a quarter less sharp than its graphics level asks (64% of the pixels: the scene's own drawing
// is what a phone's card pays most for), and the finish stretches it to the level's sharpness with a little sharpening,
// its glow and grain at the canvas's own: the work saved in the scene is about what the finish's pass costs. Not below
// the level of 0.9, where the picture is soft enough. (?lookdown=1: the frame as sharp as the level, the finish on
// top; ?lookup=1.5: the canvas that much sharper than the level, never over the screen's own or 1.5.)
// (the picture built up over several frames, ?fin=1 for now: src/temporal.js. A phone's canvas is then half as sharp again
// as the frame it draws, never over the screen's own, and never over CANVAS_MP: the kept pictures are of its size)
// (lamps: Helsinki's and Hämeenlinna's street lamps light what stands round them, through the trees: src/lamplight.js; ?lamplight=0 the round spots on the road alone)
const LAMPLIT = LOOK && BUILT_UP && LIGHT_LOOK && !isTouch && params.get('lamplight') !== '0' && !!parts[CITY].createLampLight;
// (and every car that is driven there has its lamps lit, a phone's page too: src/cars/carlights.js; ?carlights=0 without)
const WORLD_LIT = !!parts[CITY].WORLD_BEAMS && params.get('worldlamps') !== '0';
const CAR_LIT = LIGHT_LOOK && params.get('carlights') !== '0' && !!parts[CITY].createCarLights;
// (one base for all cities' lamps, and the few figures that are this city's own: src/cars/lampbase.js)
const LAMPS_HERE = CAR_LIT ? lampsHere(parts[CITY].CAR_LAMPS) : null;
// (and what of that light shows in the air, in the pass of the sun's rays: two soft beams before each car, a glow in mist, steam, smoke, dust and whirled up leaves: CAR_AIR there; ?carrays=0 without)
const CAR_RAYS = CAR_LIT && BUILT_UP && params.get('carrays') !== '0' && !!parts[CITY].CAR_BEAMS && !!parts[CITY].CAR_AIR;
const temporal = LOOK && BUILT_UP ? createTemporal({ five: isTouch, corners: params.get('corner') !== '0', deep: (NORTH || EE_MORE) && params.get('deep') !== '0', lamps: LAMPLIT, beams: CAR_LIT ? (WORLD_LIT ? parts[CITY].WORLD_BEAMS : parts[CITY].CAR_BEAMS) : null, soaked: RAIN && !isTouch }) : null;
if (temporal) sharperPictures(+(params.get('sharper') ?? (isTouch ? 0.7 : 0.5 + Math.log2(builtK(innerWidth * innerHeight * quality.pixelRatio ** 2)))));      // (by as much more as a big canvas's frame is drawn smaller)
// (the light the finish adds round the sun, in the colour of the new sky's style: `skyTonePut` below)
// (and every page without that sky, in a world whose sky is not Estonia's, has its own world's all the same, by its colours alone: src/sky/plainsky.js; ?plainsky=0 without)
const PLAIN_SKY = !(NEW_SKY && LIGHT_LOOK) && params.get('plainsky') !== '0' && parts[CITY].plainSky ? parts[CITY].plainSky(parts[CITY].SKY_FIRST) : null;
const SUN_AIR = ((NEW_SKY && !SKY_KEPT) || PLAIN_SKY) && LIGHT_LOOK ? { x: 1, y: 1, z: 1 } : null;
// (the sun's rays through the crowns, made anew for Finland's cities and Riga: src/rays/; ?sunrays=0 without)
const RAYS_ANEW = NEW_RAYS && LIGHT_LOOK && params.get('sunrays') !== '0';
// (Riga after rain: the street mirrored in its own wet stones, src/wetmirror.js; ?wetmirror=0 the picture round the car alone)
const wetMirror = LOOK && RAIN && temporal && params.get('wetmirror') !== '0' ? parts[CITY].createWetMirror({ env: DAMP.env, prev: ENV_FADE.prev, fade: ENV_FADE.k, gain: DAMP.gain, noise: NOISE }) : null;
// (the head lamps of Riga, Helsinki, Hämeenlinna and Rapla: what their light does once it has left them, src/cars/worldlamps.js; ?worldlamps=0 the beams alone)
const worldLamps = CAR_LIT && temporal && WORLD_LIT ? parts[CITY].createWorldLamps({ noise: NOISE, phone: isTouch, light: LAMPS_HERE }) : null;
const lampLight = LAMPLIT ? parts[CITY].createLampLight(renderer, { dir: `${import.meta.env.BASE_URL}data/`, stand: (NORTH || EE_MORE) && params.get('lampshade') !== '0' }) : null;
const poolsPut = () => { POOLS_NEAR.value = lampLight.on && lampLight.strength > 0 ? 62 : 0; };
// (and the damp air of its narrow streets, a computer's: src/streetair.js; ?air=0 without)
const streetAir = LOOK && RIGA && RAIN && temporal && !isTouch && params.get('air') !== '0' ? parts[CITY].createStreetAir(renderer) : EE_MORE && LOOK && temporal && !isTouch ? parts[CITY].createFloodPass() : null;      // (Estonia's: the landmarks' own lamps alone, src/floodpass.js)
const look = LOOK ? createLook(renderer, { samples: aaSamples, stretch: isTouch, temporal, sunTint: SUN_AIR, rays: RAYS_ANEW && !LEAN ? parts[CITY].RAYS_LIGHT : null, carAir: CAR_RAYS ? parts[CITY].CAR_AIR : null, wet: wetMirror, lamps: lampLight, carsLight: worldLamps, air: streetAir, lean: !RIGA && params.get('leanfin') !== '0' }) : null;
const LOOK_DOWN = isTouch ? Math.max(1, +(params.get('lookdown') ?? 1.25) || 1) : 1, LOOK_UP = isTouch ? Math.max(1, +params.get('lookup') || 1) : 1;
const CANVAS_MP = tightPhone ? 0.8 : 1.2;
// A sharper picture on a computer's low rungs for nothing (24 Dec 2026, of office laptops): under full sharpness the canvas is smaller than
// the screen and the browser stretches it, softly. The finish reads each pixel's four neighbours for a touch of sharpening already, so the
// smaller the canvas the more of it: from 0.35 at full sharpness to 1.6 at half. Held against the same view drawn at full size, standing and
// moving, on two spots of Tartu: the error 2 to 3 % less, the likeness higher and a seventh to a fifth more of the fine detail, at the same time a frame. `?lowcrisp=0`
const LOW_CRISP = params.get('lowcrisp') === '0' ? 0 : 2.5;
const canvasDpr = (dpr) => {
  if (!look) return dpr;
  if (!isTouch) look.crispUp = LOW_CRISP * Math.max(0, 1 - dpr);
  if (temporal && isTouch) {
    const drawn = dpr >= 0.9 ? dpr / LOOK_DOWN : dpr;
    const c = Math.max(drawn, Math.min(drawn * (+params.get('lookup') || 1.5), devicePixelRatio, Math.sqrt(CANVAS_MP * 1e6 / Math.max(1, innerWidth * innerHeight))));
    look.up = c / drawn;
    return c;
  }
  const c = Math.max(dpr, Math.min(dpr * LOOK_UP, devicePixelRatio, 1.5));
  look.up = c / (dpr >= 0.9 ? dpr / LOOK_DOWN : dpr);
  return c;
};
renderer.setPixelRatio(canvasDpr(quality.pixelRatio));
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = quality.shadow > 0;
renderer.shadowMap.type = THREE.PCFShadowMap;

const scene = new THREE.Scene();
skipHidden(scene);                // hidden places are not walked every frame (src/still.js)
const carLights = CAR_LIT ? parts[CITY].createCarLights(scene, { phone: isTouch, beams: !!parts[CITY].CAR_BEAMS, night: LAMPS_HERE.night, burn: LAMPS_HERE.burn, fore: LAMPS_HERE.front, heads: () => (props ? props.heads() : NO_HEADS()) }) : null;
scene.fog = new THREE.Fog(FOG_COLOR, 420, 2800);
const camera = new THREE.PerspectiveCamera(58, innerWidth / innerHeight, 0.3, quality.far);
// (what builds itself during a drive is made ready for the graphics card before it is shown: src/warm.js; ?warm=0 for the old way)
warmer.init(renderer, scene, camera, { on: params.get('warm') !== '0', send: sendTex, sendBuffer, modelMB: +params.get('modelmb') || 1.5, swaps: !isTouch });
// (the first drawing of each new kind of thing by a stand-in, where nobody sees the card at it: src/firstdraw.js)
const firstDraws = warmer.firsts = createFirstDraws(renderer, scene, sendTex);
// the scene as it goes to the screen: through the picture's finish where there is one (src/look.js)
// (the cars whose own way the kept picture goes by: ours and the three nearest others, and how high the camera stands.
// Their boxes hold the whole model: a bumper reaches up to 0.34 m past the length the car meets things with, the
// 530d's and the Passat's most, a mirror 0.18 m past the width; what stood out of the box was taken for the road's)
const moveLo = Array.from({ length: MOVERS }, () => new THREE.Vector3()), moveHi = Array.from({ length: MOVERS }, () => new THREE.Vector3());
const BOX_W = 0.25, BOX_L = 0.45, boxTop = (hl) => (hl > 4 ? 3.6 : 2.1);
// (and the road under each of them, in five figures: a point of it and its slopes, from the ground under the car's four
// corners. The boxes lean with their cars and hold a strip of the road then; what lies on that plane is the road's. A sixth where that
// plane is as steep as stairs (STAIRS; no street is): how far out the car's body and tyres reach, src/temporal.js `besideCar`)
const moveRoad = Array.from({ length: 4 }, () => new Float64Array(6)), STAIRS = 0.17;
function wideOf(hw, wheels, spec) {
  const f = wheels?.fr?.steer.position.x || 0, r = wheels?.rr?.steer.position.x || 0, t = spec?.tyreWidth;
  return Math.max(hw, f + (t ? t[0] : 0.225) / 2, r + (t ? t[1] : 0.225) / 2) + 0.03;
}
function roadUnder(out, g, hw, hl, wide) {
  const e = g.matrixWorld.elements, p = g.position, x = p.x, y = p.y, z = p.z, h = Math.sqrt(e[8] * e[8] + e[10] * e[10]) || 1;
  const s = (e[8] / h) * hl * 0.8, c = (e[10] / h) * hl * 0.8, t = (e[10] / h) * hw, u = (-e[8] / h) * hw;      // (along the car, and across it)
  const a = world.groundAt(x + s + t, z + c + u, y), b = world.groundAt(x + s - t, z + c - u, y);
  const d = world.groundAt(x - s + t, z - c + u, y), f = world.groundAt(x - s - t, z - c - u, y);
  const m = (a + b + d + f) / 4, along = (a + b - d - f) / (4 * (s * s + c * c)), across = (a + d - b - f) / (4 * (t * t + u * u));
  out[0] = x; out[1] = Number.isFinite(m) ? m : -1e4; out[2] = z;
  out[3] = Number.isFinite(m) ? along * s + across * t : 0; out[4] = Number.isFinite(m) ? along * c + across * u : 0;
  out[5] = out[3] * out[3] + out[4] * out[4] > STAIRS * STAIRS ? wide : 0;
}
const moverCars = [], byCamD = (a, b) => a.camD - b.camD, goMats = Array.from({ length: 7 }, () => new THREE.Matrix4());
// What stands in a street lamp's way (src/lamplight.js, `stand`; Finland's two cities): the posts, signs and bins of the streets, the parked cars and a
// track's barriers. Handed over once the world, its props and its parked cars are there; asked a lamp at a time
const boxesBy = [];
function lampStands() {
  if (worldLamps && props && parked) { worldLamps.things = { props: () => props, parked: () => parked.bodies }; }
  if (!lampLight?.stands || !props || !parked) return;
  lampLight.stand = {
    posts: props.standing,
    boxes(x, z, r, fn) {
      for (const b of parked.bodies) if (Math.abs(b.x - x) < r && Math.abs(b.z - z) < r) fn(b.x, b.z, -b.hl, b.hw, Math.PI / 2 - b.yaw, b.y + b.lift, b.T.ht || 1.42);
      for (const b of world.solidsNear(x, z, r, boxesBy)) { const h = b.high || (b.tall < 2.3 ? b.tall : 0); if (h > 0) fn(b.x, b.z, b.hx, b.hz, b.yaw, world.heightAt(b.x, b.z), h); }
    },
  };
}
function moversPut() {
  const small = temporal.corner;
  temporal.clear(); small?.clear();
  temporal.ground = camera.position.y - (world ? world.groundAt(camera.position.x, camera.position.z, camera.position.y) : 0);
  let n = 0;
  lampLight?.clear();
  const put = (g, hw, hl, beam, wheels, spec) => {
    if (n >= 4 || !g?.visible || !world) return;
    lampLight?.car(g, hw, hl);
    moveLo[n].set(-hw - BOX_W, -0.35, -hl - BOX_L); moveHi[n].set(hw + BOX_W, boxTop(hl), hl + BOX_L);
    roadUnder(moveRoad[n], g, hw, hl, wideOf(hw, wheels, spec));
    temporal.mover(g, moveLo[n], moveHi[n], moveRoad[n], beam); n++;
  };
  if (model && car) { put(model.group, car.halfWid, car.halfLen, carLights?.beam(''), model.wheels, car.spec); if (model.group.visible) temporal.own.o = model.group; if (model.group.visible) small?.goes(model.group.matrixWorld, car.halfWid + BOX_W, boxTop(car.halfLen), car.halfLen + BOX_L, moveRoad[0][5]); }
  if (skywheel) { n = skywheel.moving(temporal, n, MOVERS, small, true); }
  if (!mp) return;
  moverCars.length = 0;
  // (a replay's car, a drag race's two, as well as the players', and the one the camera follows first of all. `remote` knows them all;
  // `carOf`, asked here from 22 to 25 Dec 2026, knows the players' alone, so a replay's car was laid into the kept picture as if it
  // stood still: blotches on its paint, torn edges, a doubled number plate. Martin, 25 Dec 2026: "rapla focus replay looking like this")
  const l = mp.bodies(), c = camera.position, who = watch?.id;
  for (let i = 0; i < l.length; i++) { const o = l[i], far = asSeen(o.x, (o.y ?? 0) + 0.7, o.z, Math.hypot(o.x - c.x, o.z - c.z)); o.camD = o.id === who ? 0 : far; if (far < 60) moverCars.push(o); }
  // (what a car's lamps light goes with its place here, the nearest `most`: the last one's light is gone by the time another comes as near)
  const most = carLights ? carLights.most : 3;
  if (moverCars.length > most) moverCars.sort(byCamD);
  const left = moverCars.length > most ? moverCars[most].camD : 99;
  for (let i = 0; i < moverCars.length && i < 3; i++) {
    const m = moverCars[i], o = mp.remote(m.id), at = n;
    if (o?.near) put(o.model?.group, m.hw, m.hl, carLights && i < most ? carLights.beam(m.id, Math.min(1, (left - m.camD) / 5)) : null, o.model?.wheels, m.spec);
    m.stairs = n > at ? moveRoad[at][5] : 0;
  }
  if (skywheel) n = skywheel.moving(temporal, n, MOVERS, null, false);
  // (the trams that drive by their sections, nearest first: src/world/lines.js)
  const trams = railLines?.close;
  if (trams) for (let i = 0; i < trams.length; i++) {
    const c = trams[i];
    if (n < MOVERS) { const road = railLines.box(c, moveLo[n], moveHi[n]); temporal.mover(c, moveLo[n], moveHi[n], road); n++; }
  }
  // (no car that drives throws the corner shade on the road, a far one's stand-in neither: src/corner.js)
  for (let i = 0; small && i < moverCars.length && i < goMats.length; i++) {
    const o = moverCars[i], wide = i < 3 ? o.stairs : 0;
    if (wide > 0) { small.goes(mp.remote(o.id).model.group.matrixWorld, o.hw + BOX_W, boxTop(o.hl), o.hl + BOX_L, wide); continue; }      // (on stairs its box leans as it does)
    const off = o.a - o.spec.wheelbase / 2, m = goMats[i];
    m.makeRotationY(-o.yaw).setPosition(o.x + Math.sin(o.yaw) * off, o.y, o.z - Math.cos(o.yaw) * off);
    small.goes(m, o.hw + BOX_W, boxTop(o.hl), o.hl + BOX_L);
  }
  if (trams && small) for (let i = 0; i < trams.length && i < 6; i++) small.goes(trams[i].g, trams[i].u.hl + 0.15, trams[i].u.h, trams[i].u.hw + 0.2);
}
// The corner shade and the sun shafts of src/corner.js for this frame: how strong each is (the look's `corner` CORNER SHADE
// and `airsun` LIGHT BETWEEN TREES), on the rungs with the effects, and the sun's shadow picture the shafts are read from.
const cornerK = { shade: 0.8, air: 0.8 };
// Inside a hall the light is baked with the shade of every nook in it (src/world/halllight.js): what the frame's own depths say lay over it a second time, as dirt in the
// corners and dark bands across a vault, and the sun's rays fell through its roof onto the floor. So most of the one and all of the other goes while the camera is in there
// (Martin, 27 Dec 2026: "a realism update to all the insides"; `?roomshade=1` as before).
const ROOM_SHADE = params.get('roomshade') === '1' ? 1 : 0.25;
let roomK = 0, roomAt = 0;
function roomPut() {
  const now = performance.now(), step = Math.min(0.1, (now - roomAt) / 400), p = camera.position; roomAt = now;
  roomK = ROOM_SHADE < 1 && world?.litRoom(p.x, p.y, p.z) ? Math.min(1, roomK + step) : Math.max(0, roomK - step);
  if (sunRays) sunRays.indoors = roomK;
}
let cornerOn = true;
function cornerPut() {
  const c = temporal.corner;
  if (!c) return;
  const sh = lights?.sun.shadow, map = sh?.map?.depthTexture;
  const room = 1 - (1 - ROOM_SHADE) * roomK;
  temporal.shade = cornerOn ? cornerK.shade * room : 0;
  if (c.deep) c.deep.set(northLook.deep * 2.4 * room, northLook.edges * 0.45 * room);
  temporal.air = cornerOn && !isTouch && !NEW_RAYS && map && sunShade() && look?.facing > 0 ? cornerK.air : 0;      // (the new rays are that light)
  if (temporal.air > 0) { const d = sh.camera.far - sh.camera.near; c.sun(map, sh.matrix, 1 / (2 * Math.max(1, sh.camera.right)), 0.35 / d, camera); } else c.sun(null, null, 0, 0, camera);
}
const drawOrder = createDrawOrder(renderer, scene);      // (the solid things program by program: src/draworder.js)
const drawScene = () => { if (RAIN) dryPut(camera.position.x, camera.position.z); roomPut(); if (temporal?.on) { moversPut(); cornerPut(); } if (look) look.render(scene, camera); else { stepPut(camera, renderer.domElement.height); renderer.render(scene, camera); stepPut(); } drawOrder.note(); };
let fxReflect = false, mirrorLite = 1, mirrorHeld = false;      // the graphics level has room for the car's reflections of the place (applyFx; src/reflect.js)
// The streaks of speed at the screen's edges (the finish's `flow`, src/look.js; Martin, 14 Dec 2026, of the demo: "is
// there also motion blur, and would it help?"): how fast the camera itself moves over the ground, the point of the
// screen the whole picture streams out of, and where the car is in it, which stays sharp. None under 20 km/h, full at
// 100, 1.8 times from 165; none behind the menu, under GETTING READY, while the view comes down or round to the car
// after DRIVE, or for a camera that was just put somewhere.
const flowWas = new THREE.Vector3(), flowV = new THREE.Vector3(), flowP = new THREE.Vector3(), flowI = new THREE.Vector3();
let flowSet = 0;      // 0: the camera's place not known yet, 1: known, 2: and how fast it went in the frame before
function lookFlow(dt, who) {
  if (!look) return;
  const c = camera.position;
  if (flowSet && dt > 0.001) {
    flowP.subVectors(c, flowWas).divideScalar(dt);
    // (a camera put elsewhere, a view changed: its speed leaps by more in one frame than anything driven can, and then
    // there are no streaks until it has gone on evenly for two frames)
    if (flowP.lengthSq() > 400 * 400 || (flowSet > 1 && flowP.distanceToSquared(flowI) > 40 * 40)) { flowV.set(0, 0, 0); flowSet = 1; }
    else { if (flowSet > 1) flowV.lerp(flowP, 0.25); flowI.copy(flowP); flowSet = 2; }
  } else if (!flowSet) flowSet = 1;
  flowWas.copy(c);
  if (STONE_3D) stoneAt(flowV.length());      // (paving stones lie flat at speed: src/world/stone3d.js)
  if (window.__flow) camera.getWorldDirection(flowV).multiplyScalar(window.__flow);      // test hook: as if moving straight ahead at so many m/s
  let len = mode === 'drive' && !readyOn && !intro && !flyIn && camSwoop <= 0 ? Math.min(1.8, Math.max(0, (flowV.length() - 5.5) / 22.3)) : 0;
  if (len > 0) {
    // (the camera's way as the camera sees it. The streaks are right for a camera that goes the way it looks, or
    // straight back from it: going across its view, a side view's, what is far would be drawn out as long as what is
    // near, so there they fade; and from high over the car, the C view's drone or a lift, the ground is too far off
    // to streak)
    camera.updateMatrixWorld();
    flowP.copy(flowV).transformDirection(camera.matrixWorldInverse);
    len *= flowP.z * flowP.z * (1 - Math.min(1, Math.max(0, (c.y - who.y - 5) / 9)));
  }
  if (len > 0 && portal?.kick) len = Math.min(3, len + 1.6 * portal.kick);        // (going through the portal: drawn out far for a moment)
  const P = camera.projectionMatrix.elements, clamp = (x) => Math.min(20, Math.max(-20, x));
  // (the point far along its way, or the one it all streams into going backwards, which the same division gives)
  const z = Math.abs(flowP.z) < 1e-3 ? -1e-3 : -flowP.z;
  const ex = len > 0.01 ? clamp(flowP.x / z * P[0]) * 0.5 + 0.5 : 0.5, ey = len > 0.01 ? clamp(flowP.y / z * P[5]) * 0.5 + 0.5 : 0.5;
  if (!(len > 0.01)) len = 0;
  // (the car: a ball of 2.6 m round its middle, as the camera sees it; standing still too, for the sun's shafts)
  flowP.set(who.x, who.y + 0.6, who.z).applyMatrix4(camera.matrixWorldInverse);
  const d = -flowP.z;
  // (from the car itself: BUMPER sees nothing of it, BONNET has the bonnet along the bottom of the picture)
  if (eyeOn && mode === 'drive') look.flow(ex, ey, len, camera.aspect, 0.5, -0.05, camView === 'bonnet' ? 0.4 : 0, camView === 'bonnet' ? 0.17 : 0);
  else if (d < 0.6) look.flow(ex, ey, len, camera.aspect, 0.5, 0.5, 0, 0);
  else look.flow(ex, ey, len, camera.aspect, flowP.x / d * P[0] * 0.5 + 0.5, flowP.y / d * P[5] * 0.5 + 0.5, 2.6 / d * P[0] * 0.5, 2.6 / d * P[5] * 0.5);
  // (the lens blur's focus: the car's middle; from the car itself, the road some way ahead)
  if (drone?.tele > 0.01) look.focus(drone.sight, drone.tele);      // (through the drone's long lens: on what it looks at)
  else look.focus(eyeOn && mode === 'drive' ? 14 : Math.max(2, d));
}
// The sun in the frame, for its shafts through the trees (the finish's `sun`, src/look.js; Martin, 14 Dec 2026, of the
// options offered: "all of these seem needed too"): where the sky's sun is as the camera sees it, and how much the
// camera faces it (none from 65 degrees aside, all within 35).
const sunWay = sunDirection(), sunP = new THREE.Vector3();
function lookSun() {
  if (!look) return;
  sunP.copy(sunWay).transformDirection(camera.matrixWorldInverse);
  if (HAZE_BACK.on) {
    const b = Math.min(1, Math.max(0, (sunP.z - 0.17) / 0.4));
    HAZE_BACK.at = b * b * (3 - 2 * b);
    if (Math.abs(HAZE_BACK.at - HAZE_BACK.shown) > 0.01 || (HAZE_BACK.at === 0) !== (HAZE_BACK.shown === 0)) { HAZE_BACK.shown = HAZE_BACK.at; fogPut(); }
  }
  const f = Math.min(1, Math.max(0, (-sunP.z - 0.42) / 0.4)), facing = f * f * (3 - 2 * f);
  if (!(facing > 0)) { look.sun(0.5, 0.5, 0); return; }
  const P = camera.projectionMatrix.elements;
  look.sun(sunP.x / -sunP.z * P[0] * 0.5 + 0.5, sunP.y / -sunP.z * P[5] * 0.5 + 0.5, facing);
}
// (Rapla's richer look has a band of evening clouds low in its sky, sky.js; ?clouds=0 without)
const CLOUDS = LIGHT_LOOK && params.get('clouds') !== '0';
// (the look's `amber`: he, 14 Dec 2026, "the pink/lilac dusk/sky tone, could just be a touch more warmed up / made more
// amber": the sky's pink towards amber and the haze's colour with it; 0 everywhere but a Rapla page)
const HAZE_COLOR = (NEW_SKY && !SKY_KEPT && LIGHT_LOOK && parts[CITY].HAZE_MEAN) || FOG_COLOR;      // (the new sky's own: src/sky/haze.js)
const AMBER_FOG = new THREE.Color(0xe8a070);
// (and the haze with the sun at the camera's back; Martin, 15 Dec 2026, with a picture towards the sun and one away from
// it: "if the sun shines fully from the back, then i should see no lit up fog/haze at all?", and of a thinner, cooler
// haze that way "i think it could be a touch more yep": how much the camera looks away from the sun (`at`, from
// lookSun; none until 80 degrees aside, all from 125), the haze's colour that much towards blue-violet, the fog that
// is all round half of itself and the thick part's end a quarter further where far things are kept past it
// (placeHaze). The whole frame's haze by the camera's way, no value more in any program. ?hazeback=0 without.)
const COOL_FOG = new THREE.Color(0x8e88d6);
// He, two hours on: "when turning with the backside of the car to the sun, then the lilac transformation is a bit too
// much. also would be cool to still get some fogginess and haze to appear, but tuning the sliders makes it not look good
// when the sun is from the side or the front": so the way away from the sun has two values of its own, the look's
// `bhaze` (BACK-SUN HAZE: 1 the haze as towards the sun, under 1 thinner, over 1 thicker) and `bcool` (BACK-SUN HAZE
// COOL: how far its colour goes to blue-violet, 0.4 at first, too much).
const HAZE_BACK = { on: LIGHT_LOOK && params.get('hazeback') !== '0', at: 0, shown: 0, amt: 0.9, cool: 0.12 };
const FOG_DARK = { value: 0 }, FOG_GRAIN = { value: 0 }, FOG_SHOWN = new THREE.Color();
// the fog's colour from grey to more than its own (the look's `fsat`, FOG COLOUR, 1 as it was; Martin, 16 Dec 2026:
// "fog/haze colour saturation also could be added? perhaps would be interesting to reduce the color to more of a grey
// fog"): the colour drawn towards its own brightness, so a grey fog is as light as the lilac one was
const FOG_SAT = { value: 1 };
const ROSE = { x: 0.95, y: 0.66, z: 0.88 };      // (what the low clouds' colour leans to: a style of the new sky has its own)
// The low mist's and the medium mist's colour (src/world/groundmist.js): the haze's own, warmed with the sky and cooled
// with the sun at the back as the fog is, but darkened and drawn towards grey or away from it by two sliders of their own
// (the look's mdark MIST DARKNESS, 0 as the haze's colour, and msat MIST COLOUR, 0 grey, 1 the haze's colour as it is;
// Martin, 18 Dec 2026: "a separate slider that covers low and medium mist ... mist darkness and ... mist color ...
// configure them separately from the fog darkness and cloud color"; for a day before they followed fdark, fsat and lowsat)
const MIST_COL = new THREE.Color(), MIST_DARK = { value: 0 }, MIST_SAT = { value: 1 };
// (the fog's own colour: warmed with the sky, darkened by the look's fdark; the finish is told it for the fog's grain)
const fogPut = () => {
  scene.fog.color.copy(HAZE_COLOR).lerp(AMBER_FOG, 0.6 * sky.material.uniforms.uAmber.value).lerp(COOL_FOG, HAZE_BACK.cool * HAZE_BACK.shown).multiplyScalar(1 - FOG_DARK.value);
  if (FOG_SAT.value !== 1) { const c = scene.fog.color, l = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b, k = FOG_SAT.value; c.setRGB(Math.max(0, l + (c.r - l) * k), Math.max(0, l + (c.g - l) * k), Math.max(0, l + (c.b - l) * k)); }
  { const c = scene.fog.color, k = 1.08 / Math.max(0.3, 1 - FOG_DARK.value), l = (c.r * 0.3 + c.g * 0.55 + c.b * 0.15) * k;
    // (the haze's colour undarkened, a third more coloured and a quarter of the way to the sky's own rose lilac: he, of the
    // first clouds, "color is very grey, can the sky color perhaps be brought up a bit")
    // (the look's lowsat, CLOUD COLOUR, scales all of it: 0 grey of the same brightness)
    // (the trees' veil, TREES IN THE AIR, takes that colour at 1 whatever the slider: he, 17 Dec, of CLOUD COLOUR, "seems to be
    // impacting something else")
    const sat = (v, ls) => l + (v * k - l) * 1.35 * ls, rose = (w, ls) => l * 1.15 * (1 + (w - 1) * Math.min(1, ls)), mixed = (ls, o) => { o.x = sat(c.r, ls) * 0.75 + rose(ROSE.x, ls) * 0.25; o.y = sat(c.g, ls) * 0.75 + rose(ROSE.y, ls) * 0.25; o.z = sat(c.b, ls) * 0.75 + rose(ROSE.z, ls) * 0.25; };
    mixed(LOW_SAT.value, LOW_COL); mixed(1, TREE_LOOK.uAir.value); }      // (the low clouds' colour, src/lowcloud.js)
  { const c = MIST_COL.copy(HAZE_COLOR).lerp(AMBER_FOG, 0.6 * sky.material.uniforms.uAmber.value).lerp(COOL_FOG, HAZE_BACK.cool * HAZE_BACK.shown).multiplyScalar(1 - MIST_DARK.value),
      l = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b, k = MIST_SAT.value;
    c.setRGB(Math.max(0, l + (c.r - l) * k), Math.max(0, l + (c.g - l) * k), Math.max(0, l + (c.b - l) * k)); }      // (the mists' colour)
  if (typeof look !== 'undefined' && look) { FOG_SHOWN.copy(scene.fog.color).convertLinearToSRGB(); look.set({ fogCol: [FOG_SHOWN.r, FOG_SHOWN.g, FOG_SHOWN.b] }); }
};
const amberPut = (v) => { sky.material.uniforms.uAmber.value = v; fogPut(); };
const LOW_ON = LIGHT_LOOK && !LEAN && params.get('haze') !== '0' && params.get('lowclouds') !== '0';      // (the low clouds, src/lowcloud.js; ?lowclouds=0 without)
// (the fog shadows' rays in front of the sky too, where a page has its place's haze: skyRaysPut; ?skyrays=0 without)
const SKY_RAYS = LIGHT_LOOK && params.get('haze') !== '0' && params.get('skyrays') !== '0';
// (the new look's sky, src/sky/: real clouds at their real heights, in the cities that have it: NEW_SKY in src/city.js; ?newsky=0 without)
const makeSky = (NEW_SKY && LIGHT_LOOK && parts[CITY].createRealSky) || PLAIN_SKY?.make || createSky;
const sky = skyLast(makeSky({ clouds: CLOUDS, low: LOW_ON, rays: SKY_RAYS }));
// (another sky than the city's own is for trying alone, with `tune=1`: skyTry in src/sky/skypill.js)
const skyTry = NEW_SKY && LIGHT_LOOK && parts[CITY].skyTry(params);
const newSky = NEW_SKY && LIGHT_LOOK ? parts[CITY].createNewSky(renderer, scene, { phone: isTouch, fine: params.has('skyfine') ? params.get('skyfine') !== '0' : !isTouch && !xlow && !LEAN && !CHIP && !gpu.software, send: sendTex, look: parts[CITY].skyPick(skyTry ? params : new URLSearchParams(), parts[CITY].SKY_FIRST) }) : null;
// The low clouds as bodies of cloud on a computer (src/cloudvol.js; ?cloud3d=0 the layer as before): a pass of their own
// in the finish, at a sixteenth of the frame's pixels, from the frame's depths. Where it draws, the surfaces and the sky
// leave theirs out (LOW_AT.z 2, see applyFx and lowCloudPut).
// Since 17 Dec 2026 the low clouds are drifting sheets, the low mist's way (src/world/skyclouds.js; Martin, with four clips
// of rolling smoke: "scratch the existing clouds and build them based on these examples"), phones too; ?skyclouds=0 the
// clouds before (the bodies of cloud on a computer, the layer on a phone). Where they draw, LOW_AT.z is 2 (lowCloudPut).
const skyClouds = LOW_ON && params.get('skyclouds') !== '0' ? createSkyClouds(scene, scene.fog.color, { phone: isTouch, skin: newSky?.scud }) : null;
const cloudPass = LOW_ON && !skyClouds && look && !isTouch && params.get('cloud3d') !== '0' ? createCloudPass(renderer) : null;
if (cloudPass) { look.clouds = cloudPass; cloudPass.send = sendTex; scene.add(cloudPass.sheet); }      // (its noise is made behind the loading bar: after `shrinker` below)
let lowFx = false;      // (the low clouds before the surfaces on this rung: applyFx)
LOW.x = LOW_ON ? 0.6 : 0; LOW_AT.w = 0;      // (no high clouds: Martin, 16 Dec, "the clouds are coarse, perhaps remove the high clouds option and the clouds themselves fully at the moment")
if (LIGHT_LOOK) amberPut(0.35);
// (and dust in the low sun and drifting leaves round the camera at the kart track, src/world/rpl/motes.js; ?dust=0 without)
// (and at Toomemägi's and Pirita-Kose's laps since 26 Dec 2026: src/world/ee/look.js)
const MOTES_AT = EE_MORE ? parts[CITY].MOTES_AT : null;
const motes = (RICH || MOTES_AT) && params.get('dust') !== '0' ? createRaplaMotes(scene, { phone: isTouch, ...(MOTES_AT ? MOTES_AT : PARNU ? { at: [7, 215], reach: 600, mask: { n: 128, m: 900 } } : HML ? { at: [-148, 164], reach: 650, mask: { n: 128, m: 900 } } : {}) }) : null;
// (and low mist drifting over the ground round the camera, every page with the richer look: src/world/groundmist.js; the
// look's gmist LOW MIST, gmsize LOW MIST SIZE and gmwide LOW MIST WIDTH; ?gmist=0 without)
const groundMist = LIGHT_LOOK && !LEAN && params.get('gmist') !== '0' ? createGroundMist(scene, MIST_COL, { phone: isTouch, least: isTouch ? 0 : 0.3 }) : null;
// (and mist lying over the pond by the Ahvenisto circuit, whose look has no low mist elsewhere; Martin, 22 Dec 2026, the ten
// things: "the pond: morning mist, a pair of swans, a flock of birds over the wood": wide low sheets of the same program that
// show only round the pond; ?pondmist=0 without)
const pondMist = HML && LIGHT_LOOK && params.get('pondmist') !== '0' ? createGroundMist(scene, MIST_COL, { phone: isTouch, big: 2.7, seed: 6151, amount: 0, name: 'pond mist', count: isTouch ? 40 : 110, box: 230 }) : null;
if (pondMist) pondMist.spot = { x: -355, z: 277, r: 118, add: 1.7 };
// (the medium mist, Martin 17 Dec: "add medium mist? so the floor of that one is higher": the same, its floor 4 m up,
// bigger patches; the look's gmmid MEDIUM MIST, gmmidh MEDIUM MIST FLOOR, gmmidsz MEDIUM MIST SIZE; ?gmmid=0 without)
const midMist = LIGHT_LOOK && !LEAN && params.get('gmist') !== '0' && params.get('gmmid') !== '0' ? createGroundMist(scene, MIST_COL, { phone: isTouch, lift: 4, big: 1.8, seed: 9277, amount: 0.3, spread: 0.6, name: 'medium mist', least: isTouch ? 0 : 0.28, under: 6 }) : null;
sky.scale.setScalar(quality.far * 0.9);
scene.add(sky);
const lights = createLights(scene, quality.shadow);
if (NEW_TREES && quality.realTrees) parts[CITY].loadTrees(renderer, { small: isTouch || !!xlow, tight: tightPhone, sun: lights.sunOffset });      // (on their way while the map is read: src/trees/index.js)
// The sun's shadow of what stands still kept on the card and drawn again only when its box moves or every
// half second; each frame it is copied back and only what moves is drawn over it (src/shadowcache.js; Martin, 17 Dec
// 2026, the night's ideas: "keep the tree and house shadows still and only redraw what moves"; ?shadowcache=0 the old way).
// Computers only: a phone casts no trees' shadows, its pass is the car's and a few things'.
// (?fin=1, CALM_SHADOW in src/city.js: the still part drawn in three frames, seldom while nothing changes, and
// phones have it, an iPhone with little memory in one frame and one buffer; `&shadowparts=1`)
const SHADOW_PARTS = CALM_SHADOW ? Math.min(3, Math.max(1, +(params.get('shadowparts') || (tightPhone ? 1 : 3)))) : 1;
const SHADOW_KEPT = (!isTouch || CALM_SHADOW) && params.get('shadowcache') !== '0';
// Where the box of that shadow stands, and what of it shows (src/sunbox.js): the box steps some 16 m at a time, two or three times a second at speed, and
// what shows goes along with the car evenly inside it. (`&sunbox=0` in its steps of 6 m, all of it showing, as it was till 26 Dec 2026)
const sunBox = createSunBox(lights.sun, { keep: SHADOW_KEPT, steps: params.get('sunbox') === '0', parts: SHADOW_PARTS, dots: LEAF_EDGE ? 4 : 1 });
// (whole places out of the picture asked about once, not piece by piece: src/groupcull.js; round the shadow's own keeper on both sides)
const groupCull = createGroupCull(renderer, scene, lights.sun);
groupCull.inner();
const shadowCache = SHADOW_KEPT ? createShadowCache(renderer, lights.sun, scene, { parts: SHADOW_PARTS, calm: CALM_SHADOW, shown: sunBox.shown, ahead: () => { if (sunBox.ahead()) sunStands(); } }) : null;
groupCull.outer();
// the light where its box stands, and the trees that throw their shade into it (src/world/scenery.js)
function sunStands() {
  lights.sun.position.copy(lights.sun.target.position).add(lights.sunOffset);
  treeShadowBox(sunBox.mid, lights.sunOffset, lights.sun.shadow.camera.right);
}
function sunFrame(dt, p, lead) {
  if (sunBox.place(p, lead, lights.sunOffset, dt)) shadowCache?.stir();
  sunStands();
}
// what stands wholly behind something is left out of the frame's drawing (src/occlude.js): pages with the richer look
const occlusion = createOcclusion(renderer, scene, camera, haze, RICH_LOOK || RICH_TOWN || params.get('occlude') === '1');
// The light's height over the ground, the look's `sunh` (SUN HEIGHT, degrees; 26 as it has been): the sky's own sun stands
// at 5.5 degrees for the evening and the light that lights things and casts their shadows comes from 26 (Martin, 16 Dec
// 2026, of the trees' shadows through the fog: "what if we would raise the sun a bit?"). Higher, the shadows are shorter
// and fall more steeply, and more of the ground and the air between the trees is lit, so the shade reads as shafts.
// The sky, the sun in the frame, the road's sun streak and the lens keep the evening's sun.
const SUN_H = { value: 26 };
function sunHeight(deg) {
  SUN_H.value = Math.min(70, Math.max(10, deg));
  lights.sunOffset.copy(sunDirection(THREE.MathUtils.degToRad(SUN_H.value))).multiplyScalar(300);
  if (NEW_RAYS) sunTo(THREE.MathUtils.degToRad(SUN_H.value));      // (the sky's sun with it, src/world/sky.js)
  try { skids?.setSun(lights.sunOffset); } catch { /* (before the marks are made: they take it when they are) */ }
}
// Sun rays through the woods as placed sheets of light (src/world/sunrays.js; the look's `srays` SUN RAYS, 1; ?sunrays=0
// without; Martin, 16 Dec 2026: the fog shadows' rays read from the shadow picture came out as blobs, "lets start with
// option 2 indeed"): pages with the richer look, phones too.
const sunRays = RAYS_ANEW ? parts[CITY].createRays({ phone: isTouch || !!xlow, tight: tightPhone, sunOffset: lights.sunOffset }) : LIGHT_LOOK && !LEAN && params.get('sunrays') !== '0' ? createSunRays(scene, { sunOffset: lights.sunOffset, phone: isTouch, tight: tightPhone }) : null;
const gpuTimer = createGpuTimer(renderer.getContext());
// every frame's own time on the card while driving, with what the frame did (src/cardframes.js: frames the card
// finished after the screen's refresh, which neither the hitch account nor the average above can see)
const cardFrames = createCardFrames();
// whether that timer can be believed (src/cardtrust.js; Martin, 24 Dec 2026: his Mac's reads longer than there is time for)
const cardTrust = createCardTrust(keptRead(`${gpu.renderer} ${/(?:Chrome|Firefox|Version)\/\d+/.exec(navigator.userAgent)?.[0] || ''}`));
// and one it cannot, but which reads far more than it does when all is well (src/strain.js; ?strain=0)
const strain = params.get('strain') !== '0' ? createStrain() : null;
gpuTimer.each = (ms, what) => {
  if (what >= CARD_START) { startW?.note(what - CARD_START, ms); return; }      // (a view of the start's weighing, `startWeigh`: no frame)
  const driving = mode === 'drive' && !readyOn && !barOrGhost() && !document.hidden;
  cardFrames.note(cardTrust.fair(ms), what, gfx.meter.frame, driving);
  // (a frame that sent something or drew a thing for the first time is long for its own reason: not judged)
  { const w = weighing(); if (w) { if (!(what & (CARD_SENT | CARD_FIRST))) w.note(ms); return; } }      // (the effect weigh's frames: nothing else judges them)
  if (cardTrust.wrong) { cardTrust.card(ms); if (driving && !(what & (CARD_SENT | CARD_FIRST))) strain?.card(ms); return; }
  cardTrust.card(ms);
  if (!driving) hold.reset(); else if (!(what & (CARD_SENT | CARD_FIRST))) { holdTo(hold.note(ms, gfx.meter.frame)); cardPeak = Math.max(cardPeak, ms); }
};
// The card's own time of the frames that came back since the last frame drawn, the longest of them (-1: none came back,
// or only frames that sent something or drew a thing for the first time, which are long for their own reason). The AUTO
// frame rate and the sharpness steps judged the card by its running average (gpuTimer.ms, nine tenths the frames
// before), and a card at 10 ms with every sixth frame at 21 never read late to them: 100 frames of 600 past the refresh
// and not one averaged reading over the limit (an outside review, 20 Dec 2026; the mirror's look round on Martin's Mac is
// such a beat). They are given each frame's own time now, the average only where none came back. (cardNow, each frame.)
let cardPeak = -1;
function cardNow() {
  if (!gpuTimer.available || cardTrust.wrong) return null;
  const v = cardPeak >= 0 ? cardPeak : gpuTimer.ms;
  cardPeak = -1;
  return v;
}
function cardWhat(progs0, tex0) {
  return ((reflect ? reflect.did : -1) + 1) | (sentNow > 0 || carSent > 0 ? CARD_SENT : 0)
    | ((renderer.info.programs?.length || 0) > progs0 || renderer.info.memory.textures > tex0 ? CARD_FIRST : 0)
    | (shadowCache?.did ? CARD_SHADOW : 0) | (waterMirror?.drew ? CARD_WATER : 0);
}
// whether the frame is another size than the last one, or another graphics level (only the account of hitches asks: src/hitches.js)
let rowsWas = 0, levelWas = -1;
function sizeWhat() {
  const rows = look ? look.rows : renderer.domElement.height, lv = gfx.level, w = (rows !== rowsWas && rowsWas ? CARD_SIZE : 0) | (lv !== levelWas && levelWas >= 0 ? CARD_LEVEL : 0);
  rowsWas = rows; levelWas = lv;
  // (its pictures are made anew in this frame, the second of each pair in the next: a stop in either is named by it, not as "new pictures")
  lastFrame.sized = w & CARD_SIZE ? 2 : Math.max(0, (lastFrame.sized | 0) - 1);
  return w;
}
const lag = createLag(renderer.getContext());   // how far the picture is behind the game (see createLag)
let lagTurn = 0;      // (a marker sends the card off with what it has so far: every frame while the start waits for the card, then one in twelve, for the options' line)
// short hitches while driving and what each was (src/hitches.js), for the options window and /stats
const hitches = createHitches({ report: (h) => stats.hitch(h) });
let driveT = 0, openT = 0, menuT = 0;      // (DRIVE pressed; its loading bar gone and the road open; the garage up)
// Other players' cars drawn whole on an older iPhone (src/net/multiplayer.js LEAN_KINDS): none while the garage's still picture lies over the road
// nor in a drive's first seconds, when the map, the ground and the pictures all come at once; two kinds, near, in its first minute; then
// as on every phone. After a page that died that early (src/early.js) one kind, or none. The rest are their stand-ins, as past 120 m.
const NO_KINDS = [0, 0], ONE_KIND = [1, 40], TWO_KINDS = [2, 60];
function wholeCars() {
  if (!(smallPhone || EARLY) || watch?.active) return null;
  const s = mode !== 'drive' || barOrGhost() ? 0 : (performance.now() - Math.max(driveT, openT)) / 1000;
  return s < (EARLY ? 25 : 12) || EARLY > 1 ? NO_KINDS : EARLY ? ONE_KIND : s < 60 ? TWO_KINDS : null;
}
// What an iPhone's page was at, kept by the crash guard's mark every second of its first two minutes and told to the statistics by the next
// page if this one dies (src/stats.js): where (in the garage `g` says for how many seconds, -1 after a drive), how many others are online and drawn whole,
// what is being built, the lighter start's step, how much less of the look (src/lighter.js).
function deathClue() {
  return { at: mode === 'loading' ? 'load' : mode !== 'drive' ? 'garage' : barOrGhost() ? 'bar' : Math.round((performance.now() - Math.max(driveT, openT)) / 1000),
    g: drivenOnce ? -1 : Math.round((performance.now() - menuT) / 1000),
    o: mp?.count || 0, k: mp?.kinds || 0, w: RIGA ? hiddenAt() : carModels?.carWork?.() || jobs.first, e: EARLY, l: LIGHTER, n: PAGES, c: OWN_PROCESS };
}
// (a city still behind its key is named nowhere on /stats, nor what is built there: which of its tracks the car is at as a number, 1 the circuit, 2 the rallycross, 3 the speedway, 0 none of
// them; the graphics level; `b` while something is being built; and where the browser gave the page no process of its own, `h` with how many pages that one has held since it was new, 2 Jan 2027.
// 30 Dec 2026, Martin: "iphone 13, speedway, with chrome crashed unfortunately", and such a page had left no word)
const hops = (() => { try { return IOS && !OWN_PROCESS ? ` h${sessionStorage.getItem('kvissuroam.went') || 0}` : ''; } catch { return ''; } })();
const hiddenAt = () => `t${speedLap && speedLap.away(car.x, car.z) < 320 ? 3 : rx?.on ? 2 : race?.near ? 1 : 0} l${gfx.level}${jobs.first ? ' b' : ''}${hops}`;
// how far the camera sees (the extra low level pulls it in): the haze ends just before it, the sky dome follows
// A place's own haze (Martin, 14 Dec 2026: "Distance haze tuned per place, so detail fades out before it's needed",
// tried in Rapla; ?haze=0 the one haze of everywhere else). Rapla's kart track lies in a clearing of the woods: the
// trees round it stand 60 to 250 m off and nothing behind them is ever seen, so there the haze begins at 12 m and ends
// at 420 (15 and 520 the first morning; nearer since he asked whether "a bit of fog" would not help the background,
// the same day), where the game's own goes from 420 m to 2.8 km. The tree line gets its depth from it (the near trees
// clear, the far ones going pink), and what the haze hides wholly is neither drawn (haze in src/still.js) nor loaded:
// the map loads to the haze's end and no further, 500 m at the track where a desktop loaded 1000 (see `loadR`; a
// phone loads 520 m at most anyway). In the town the streets are long and straight, and the haze goes from 120 m to 1.4 km.
// Between the two it changes with the car's distance from the track, 450 to 900 m, so it is never seen to move.
// Since 15 Dec 2026 Rapla's town has the track's haze (Martin, of BACK-SUN HAZE that barely showed on the town's trees:
// "for instance the same haze in the town as on the track ... which would be more easy on the resources?", then "yep
// lets try that one"): the haze, the far things kept and the sliders the same everywhere, the map loaded no further
// than at the track (450 m where it was 1.4 km). `?townhaze=0` is the town's long haze as it was.
// From high up (the drone behind the opening menu flies 130 m over the track, the C view, a replay's camera) one looks
// down through it, not along it: from 15 m over the ground it thins, and from 70 m it begins at 150 m and ends at
// 800 or the place's own end if that is further, so the track is clear from the drone and the edge of what is loaded
// still lies in it.
// The Audru circuit's trial (?rich=1 in Pärnu) lies in open fields, its far side 750 m from the line: its haze ends at
// 1.3 km round the circuit (the town's 1.4 km further off), so the whole lap stays in view and only the woods beyond fade.
// Tartu's trial (?rich=1 on a Tartu page) is a town of long streets: its haze is the same everywhere (`town`), thick by
// 600 m and the far things kept thinly to 900 (TARTU's line in LOOK_OPTS), so a computer loads the map to 980 m where
// it loaded 1000 and draws to 1 km where it drew 5.2; a phone loads 520 m at most whatever the haze.
// Tallinn's (?rich=1 on a Tallinn page) is Tartu's, a town's haze the same everywhere.
const HAZE = !LIGHT_LOOK || params.get('haze') === '0' ? null : RICH_TOWN || BORN_NEW ? { x: 0, z: 0, r0: 1, r1: 2, at: [0, 1400], keep: 0, away: [0, 1400], high: [150, 1400], town: true } : PARNU ? { x: 7, z: 215, r0: 700, r1: 1200, at: [0, 1300], keep: 0, away: [120, 1400], high: [150, 1400] } 
  // (Ahvenisto, 20 Dec 2026: a lap of 900 by 700 m in a pine wood on a ridge, Rapla's near haze over all of it and no town yet)
  : HML ? { x: -135, z: 120, r0: 750, r1: 1200, at: [12, 420], keep: 0, away: [120, 1400], high: [150, 800] }
  : { x: 48, z: -37, r0: 450, r1: 900, at: [12, 420], keep: 0, away: [120, 1400], high: [150, 800], town: params.get('townhaze') !== '0' };
let levelFar = Infinity;         // how far the graphics level sees
// An older iPhone (4 to 6 GB, src/iphone.js) keeps half the haze's reach (Martin, 20 Dec 2026, after his son's iPhone 13
// reloaded on the ERM jump: "haze1 and haze2 ... a ratio of 0.5 on iphones old models? still keep erm itself"): the look's
// HAZE TO and FAR TREES KEPT TO are halved where they are put (lookPut) and given back whole to the sliders (lookGet), so
// the map loads, builds and holds half as far round the car (loadR). The ERM stays: its hall builds within 850 m whatever
// the haze, and its far form (src/world/ermfar.js) stands out to 3 km. ?hazek=1 the whole haze, ?hazek=0.7 another share.
const HAZE_K = HAZE && (params.has('hazek') ? Math.min(1, Math.max(0.2, +params.get('hazek') || 1)) : IPHONE && !NEW_IPHONE ? 0.5 : 1);
if (HAZE && HAZE_K < 1) { HAZE.at[1] *= HAZE_K; console.info(`haze at ${HAZE_K} of its reach (an older iPhone)`); }
const GROUND_REACH = !!HAZE && params.get('groundreach') !== '0';
let hazeEnd = Infinity;          // where the place's haze ends for a camera on the ground (m; Infinity with no haze of its own)
let hazeNow = Infinity;          // and for the camera as high as it is now
let hazeKnee = 0;                // where the haze's thick part ends when far things are kept past it (m; 0: the haze as it was)
function setFar(m) { levelFar = m; fitFar(); }
function fitFar() {
  // (the camera sees just past the haze's end: the sky's dome is drawn at nine tenths of that, in front of nothing)
  const far = Math.min(quality.far, levelFar, hazeNow * 1.12);
  if (Math.abs(camera.far - far) > 1) {
    camera.far = far; camera.updateProjectionMatrix();
    sky.scale.setScalar(far * 0.9);
  }
  const ff = Math.min(hazeNow, Math.min(quality.far, levelFar) < quality.far ? Math.min(quality.far, levelFar) * 0.95 : 2800);
  // (on a page with a place's haze the fog's end is whole metres, and what stands after its point says where the thick
  // part ends as a share of it: see the fog's lines below)
  scene.fog.far = !HAZE ? ff : Math.floor(ff) + (hazeKnee > 0 && hazeKnee < ff * 0.97 ? Math.max(0.02, hazeKnee / Math.floor(ff)) : 0);
}
// (the look's `mist`, 0 to 0.9: how much of the haze lies over what is right before the camera. Martin, 14 Dec 2026: "is
// the haze really the fog? what if there was some general fog around - could it be added and also as a slider")
const MIST = { value: 0 };
// That fog lies thinner over what is near (Martin, the same hour: "if i view the car, then the car should remain fairly
// crisp, fog needs to affect the view to the car just a touch less"): with the haze begun behind the camera, which
// only the mist does, a thing right before the camera gets two fifths of its fog and all of it from 30 m on. One
// line in three.js's own fog for every material, made before any program is; with no mist nothing changes.
// How much deeper the kept far trees' tone is than the haze (he, that evening, of 16 %: "lets try something more drastic";
// with far trees kept to 450 m their tops filled the gaps between the near trees as a pale wall). `?fartone=0.16` the old.
// and the same deeper tone in the plain haze (no far trees kept past HAZE TO), easing to the haze's own colour over
// its last fifth so the far edge still meets the sky (he, with far trees kept to 250 under HAZE TO 270: "they are
// still fairly white in the back?"). `?plaintone=0` the old.
const PLAIN_TONE = !/[?&]plaintone=0/.test(location.search);
// The sun's shadow fades out over the last 14 m of what shows of it (16 along the sun's way) instead of stopping at an
// edge (Martin, 17 Dec 2026, with a recording of the Toomemägi lap: "the tree shades etc ... a bit too sudden steps"), and none of it is
// read outside that or while it has no strength. Lines in three's own shadow lines: no read, no program more. `?shadowedge=0` the hard edge.
sunWinLines(params.get('shadowedge') !== '0');
// The sun's light on a car's paint and glass with an even soft edge where the rays are made anew: three.js turns its five reads of the shadow's picture
// by a pattern of the screen, and in the clear coat, where the sun's own spark is many times brighter than white, that pattern stood as a screen of fine
// dots round every fleck of sun that comes through the leaves (the 190E's roof at Ahvenisto, 24 Dec 2026). There nine reads in three rows, the same for
// each pixel, the middle ones counting for more. Lines in three's own function, the cars' materials alone; no program more. `?carsoft=0` without.
if (NEW_RAYS && params.get('carsoft') !== '0') {
  const n0 = THREE.ShaderChunk.shadowmap_pars_fragment, a = n0.indexOf('float phi = interleavedGradientNoise('), b = n0.indexOf(') * 0.2;', a) + 8, at = (x, y) => shadowRead('shadowMap', `vec3( shadowCoord.xy + vec2( ${x}.0, ${y}.0 ) * radius, shadowCoord.z )`);
  if (a < 0 || b < a) console.warn('the sun on cars: three\'s shadow lines not found');
  else THREE.ShaderChunk.shadowmap_pars_fragment = `${n0.slice(0, a)}
				#ifdef PHYSICAL
				shadow = 0.25 * ${at(0, 0)} + 0.125 * ( ${[[-1, 0], [1, 0], [0, -1], [0, 1]].map(([x, y]) => at(x, y)).join(' + ')} )
					+ 0.0625 * ( ${[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, y]) => at(x, y)).join(' + ')} );
				#else
				${n0.slice(a, b)}
				#endif
${n0.slice(b)}`;
}
// A shadow sharp by what throws it and soft further off (Finland's two cities; Martin, 26 Dec 2026, of nine ways to "play more with the light and shade":
// "do all 1-9"): two reads of the same picture first, some way to each side, ask whether what stands in the light is over 6 m off along it, or over 25, and
// the five reads after them stand as far apart as the moon's own disc would have them: under a texel for a post or a kerb, some 0.12 m for a wire, 0.3 for a
// roof across the street. Spread that far, each read goes by the slope of the ground it lands on (the light comes in low, and 0.3 m to the side was a metre
// deeper in). Their pattern turns from frame to frame and is evened out in the picture kept over several (src/temporal.js), so without that picture, on
// phones and in the other cities the lines are three's. In three's own function, no program more. `?softfar=0` without.
// (x: the turn, y: how far apart, 0 as three.js has it, z: a metre along the light in the picture's depth)
const SHADE_SOFT = { x: 0, y: 0, z: 0 };
const SOFT_FAR = NORTH && BUILT_UP && !isTouch && params.get('softfar') !== '0';
if (SOFT_FAR) {
  const n0 = THREE.ShaderChunk.shadowmap_pars_fragment, i = n0.indexOf('float shadow = 1.0;');
  const f0 = 'float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;', a = n0.indexOf(f0, i), b = n0.indexOf(') * 0.2;', a) + 8, h = n0.lastIndexOf('float getShadow(', i), w = 'shadowCoord.xyz /= shadowCoord.w;', d = n0.indexOf(w, h);
  if (a < 0 || b < a || d < 0 || d > a) console.warn('soft far shadows: three\'s shadow lines not found');
  else {
    const at = (k) => `softRead( shadowMap, shadowCoord.xyz, vogelDiskSample( ${k}, 5, phi ) * wide, slope )`;
    THREE.ShaderChunk.shadowmap_pars_fragment = `${n0.slice(0, h)}uniform vec3 shadeSoft;
		float softRead( sampler2DShadow shadowMap, vec3 c, vec2 o, vec2 slope ) { return ${shadowRead('shadowMap', 'c + vec3( o, clamp( dot( slope, o ), - 1.6 * shadeSoft.z, 1.6 * shadeSoft.z ) )')}; }
		${n0.slice(h, d)}${w}
			vec3 sx = dFdx( shadowCoord.xyz ), sy = dFdy( shadowCoord.xyz );${n0.slice(d + w.length, a)}float phi = ( interleavedGradientNoise( gl_FragCoord.xy ) + shadeSoft.x ) * PI2;
				if ( shadeSoft.y > 0.0 ) {
					float det = sx.x * sy.y - sx.y * sy.x;
					vec2 slope = abs( det ) > 1e-14 ? vec2( sy.y * sx.z - sx.y * sy.z, sx.x * sy.z - sy.x * sx.z ) / det : vec2( 0.0 ), wide = 2.4 * texelSize, o = vec2( cos( phi ), sin( phi ) );
					float mid = 1.0 - softRead( shadowMap, shadowCoord.xyz - vec3( 0.0, 0.0, 6.0 * shadeSoft.z ), o * wide, slope ), far = 1.0 - softRead( shadowMap, shadowCoord.xyz - vec3( 0.0, 0.0, 25.0 * shadeSoft.z ), - o * wide * 1.6, slope );
					wide = ( 0.55 + shadeSoft.y * ( 1.2 * max( mid, far ) + 2.8 * far ) ) * texelSize;
					shadow = 0.2 * ( ${[0, 1, 2, 3, 4].map(at).join(' + ')} );
				} else
				${n0.slice(a + f0.length, b)}${n0.slice(b)}`;
    for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.directionalLights) u.shadeSoft = { value: SHADE_SOFT }; }
    THREE.UniformsLib.lights.shadeSoft = { value: SHADE_SOFT };
  }
}
// And the pattern those reads are turned by goes on from frame to frame wherever the picture is built up over several, its streaks another way each time (src/pattern.js):
// it stood still on the screen, and lay as fine diagonal lines along every soft edge of a shadow.
let shadePatNo = 0;
const SHADE_PAT = BUILT_UP && !isTouch && params.get('turnpattern') !== '0' ? unturned() : null;
if (SHADE_PAT) {
  const n0 = THREE.ShaderChunk.shadowmap_pars_fragment, f = 'float interleavedGradientNoise( vec2 position ) {', l = 'return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );';
  if (!n0.includes(f) || !n0.includes(l)) console.warn('the shadow\'s pattern: three\'s lines not found');
  else {
    THREE.ShaderChunk.shadowmap_pars_fragment = n0.replace(f, () => `uniform vec3 shadePat;\n\t\t${f}`).replace(l, () => `return ${pattern('shadePat', 'position')};`);
    for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.directionalLights) u.shadePat = { value: SHADE_PAT }; }
    THREE.UniformsLib.lights.shadePat = { value: SHADE_PAT };
  }
}
// (and three's own five reads, on Windows: src/shadowread.js)
if (OWN_SLOPES) THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replace(/texture\( shadowMap, (vec3\( shadowCoord\.xy \+ vogelDiskSample\( \d, 5, phi \) \* radius, shadowCoord\.z \)) \)/g, (_, at) => shadowRead('shadowMap', at));
const FAR_TONE = { value: (() => { const m = /[?&]fartone=([\d.]+)/.exec(location.search); return m ? Math.min(0.95, +m[1]) : 0.55; })() };
// (the look's `ftone`, FAR ROWS HELD since the night of 15 Dec: 0 the haze grows to the end as before #1855, 0.95 the far
// rows keep the haze of the thick part's end; no value reaches the programs for it either; on a page with a place's haze the
// fog's beginning is whole metres and its fraction is the tone, as the end's fraction is the thick part's end)
// Only what a page can use is in its programs (the night of 17 Dec 2026, Martin: "find ways ... to optimize ... phone"): a
// phone never has the low clouds before its surfaces (the sky's alone) nor the fog shadows, and a page with the drifting
// sheets has the surfaces' low clouds of no rung (LOW_AT.z 2). Their lines were in every program all the same, behind a
// uniform: a phone's plain program was 27 KB of source after its defines, its compile and its registers paying for a
// loop of eight shadow reads and the clouds' noise that never ran.
const SURF_LOW = !isTouch && !skyClouds;
THREE.ShaderChunk.fog_fragment = THREE.ShaderChunk.fog_fragment.replace('float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );',
  'float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );' + (HAZE ? `
  float lcA = 0.0;
  // Far things kept in a near haze (Martin, 15 Dec 2026, of HAZE TO: "i would like to bring it as in as possible, to
  // get some of the light rays go through, but i dont like that the scenery gets totally cut a bit far away. possible
  // to change it that the haze starts stronger from the beginning and then if the meters are close, you'd still keep
  // some of the trees for longer distance"): the haze rises fast to two thirds by its own end (the knee: the share
  // of the fog's end that stands after its point) and only the rest takes till the end the far things are kept to.
  // Two thirds by its end, and what is kept past it in a deeper tone of the haze (he, that evening: "the far away trees
  // before they fade out, they are very light, a bit ghost-like. perhaps the whitening of those could be less severe?"):
  // at four fifths of the haze's own colour they stood as pale ghosts.
  // FAR TREES DARKER (fract of fogNear) holds the far rows at the haze of the rows before them, so no row is paler
  // than those, and none darker either: the haze only ever grows with distance, it stops growing. Nothing nearer than
  // the thick part's end changes (he, of the slider that night: "the slider also changes other parts darker ... the
  // infield grass ... i mainly meant the very far last rows of trees", then "i actually would like to see that no
  // farther rows of trees are darker than the ones before it (potentially maximally the same)": a darker colour of
  // the haze made the last rows the darkest of all).
  float hazeKnee = fract( fogFar ), hazeHold = fract( fogNear );
  if ( hazeKnee > 0.0 ) {
    float hazeIn = smoothstep( fogNear, hazeKnee * fogFar, vFogDepth ), hazeTail = smoothstep( hazeKnee * fogFar, fogFar, vFogDepth );
    fogFactor = 0.68 * ( 1.0 - ( 1.0 - hazeIn ) * ( 1.0 - hazeIn ) ) + 0.32 * hazeTail * ( 1.0 - hazeHold );${RIGA && PLAIN_TONE ? `
    // (Riga's haze goes over into Biķernieki's, whose far things end with it, src/world/riga/biklook.js: without a jump from the one form to the other)
    float hazeAll = smoothstep( fogNear, fogFar, vFogDepth );
    fogFactor = mix( fogFactor, mix( hazeAll, min( hazeAll, smoothstep( fogNear, fogFar, 0.7 * fogFar ) ), hazeHold ), smoothstep( 0.9, 0.948, hazeKnee ) );` : ''}
  }${PLAIN_TONE ? ` else fogFactor = mix( fogFactor, min( fogFactor, smoothstep( fogNear, fogFar, 0.7 * fogFar ) ), hazeHold );` : ''}
  // Low clouds over the trees (the look's lowc, src/lowcloud.js): what of them stands in front of this surface, in
  // their own paler colour, laid over the haze with the fog shadows' shade and rays (lcA, at the fog's last line)
  ${SURF_LOW ? `if ( lowCloud.x > 0.0 && lowAt.z > 0.5 && lowAt.z < 1.5 ) {
    vec3 lcRay = vFogView * mat3( viewMatrix );
    float lcLen = length( lcRay );
    lcA = lcCover( cameraPosition, lcRay / max( lcLen, 1e-3 ), 0.0, lcLen ) * ( 1.0 - fogFactor );
  }` : ''}` : '') + `
  fogFactor *= ( fogNear < 0.0 ? 0.4 + 0.6 * smoothstep( 4.0, 30.0, vFogDepth ) : 1.0 );`);
// The fog's steps' planes (z: metres driven along the heading, kept under 72; x: 1 for the fog shadows' four shells), read by the fog shadows' shells and
// the sky's rays: one uniform every material shares (`fogPatch`). Its patchy fog went on 16 Dec 2026 (Martin: "i have
// turned it down everywhere and it can be fully removed").
const FOG_PATCH = { x: 0, y: 0, z: 0 };
let fogWas = null;
// (the trees' shadows through the fog, below: x how strongly, set by the look's `fshadow` while the sun's shadow is on
// and the rung keeps the effects, see applyFx; y how far along the way the shadow's picture is read, m)
const FSHADOW = { value: 1, on: !/[?&]fogshade=0/.test(location.search) };      // (?fogshade=0 without)
// (z: the shadow's depth, its far less its near, m; w: the look's `fslit` FOG SHADOW LIGHT, how much of the lit air's
// brightening and added light is kept: with the placed sun rays on, the rays are theirs and the fog shadows keep mostly
// the shade, Martin 16 Dec 2026: "keep the lows")
const FOG_SHADE = { x: 0, y: 70, z: 650, w: LIGHT_LOOK && params.get('sunrays') !== '0' ? 0.3 : 1 };
if (HAZE) {
  THREE.ShaderChunk.fog_pars_vertex = THREE.ShaderChunk.fog_pars_vertex.replace('varying float vFogDepth;', 'varying float vFogDepth;\n\tvarying vec3 vFogView;');
  THREE.ShaderChunk.fog_vertex = THREE.ShaderChunk.fog_vertex.replace('vFogDepth = - mvPosition.z;', 'vFogDepth = - mvPosition.z;\n\tvFogView = mvPosition.xyz;');
  THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('varying float vFogDepth;', `varying float vFogDepth;
  varying vec3 vFogView;
  uniform vec3 fogPatch;`);
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) u.fogPatch = { value: FOG_PATCH }; }
  THREE.UniformsLib.fog.fogPatch = { value: FOG_PATCH };
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) { u.lowCloud = { value: LOW }; u.lowAt = { value: LOW_AT }; u.lowCol = { value: LOW_COL }; } }
  THREE.UniformsLib.fog.lowCloud = { value: LOW }; THREE.UniformsLib.fog.lowAt = { value: LOW_AT }; THREE.UniformsLib.fog.lowCol = { value: LOW_COL };
  THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('uniform vec3 fogPatch;', 'uniform vec3 fogPatch;' + (SURF_LOW ? LOW_GLSL : '\n  uniform vec4 lowCloud;\n  uniform vec4 lowAt;\n  uniform vec3 lowCol;'));
  // The lens blur's distances (the look's dof, src/look.js): each surface that is not see-through writes how far it is
  // into the frame's alpha (1 at the camera, less the farther), which nothing else reads, while the frame itself is drawn with the blur on (DOF.x).
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) u.fogDof = { value: DOF }; }
  THREE.UniformsLib.fog.fogDof = { value: DOF };
  THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('uniform vec3 fogPatch;', 'uniform vec3 fogPatch;\n  uniform vec4 fogDof;');
  THREE.ShaderChunk.fog_fragment = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', `gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
  #ifdef OPAQUE
  #ifdef DOF_GROUND
  float dofD = max( vFogDepth / fogDof.z, min( vFogDepth, fogDof.w ) );
  if ( fogDof.x > 0.0 ) gl_FragColor.a = fogDof.y / ( dofD + fogDof.y );
  #else
  if ( fogDof.x > 0.0 ) gl_FragColor.a = fogDof.y / ( vFogDepth + fogDof.y );
  #endif
  #elif defined( STANDARD )
  if ( fogDof.x > 0.0 && opacity > 1.0005 ) gl_FragColor.a = fogDof.y / ( vFogDepth + fogDof.y );   // (a solid car's: SOLID in src/cars/carkinds.js)
  #endif`);
  // The trees' shadows through the fog (the look's `fshadow`, FOG SHADOWS; Martin, 16 Dec 2026, of foggy Toomemägi: "tree
  // shadows in the foggy roads ... should they also play a bit with how the light falls in a more visible way? like cast
  // shadows not only to the road but through the fog, giving it some nice depth as you move through it ... without cost",
  // then "add the fog shadows under just rich=1" and "everywhere, all cities and places under rich=1"). Along the way to
  // each pixel, six reads of the sun's shadow picture the frame already has, from the camera to as far as the shadow's box
  // reaches (FOG_SHADE.y m), set off by a pattern fixed on the screen: the fog in a tree's shadow is darker, so the light
  // between the crowns stands in the fog as shafts. Lines in three.js's own fog and shadow chunks, only where the sun's
  // shadow is on (FOG_SHADE_OK is said inside the shadow's own block), so no program is added; nothing drawn.
  for (const k in THREE.ShaderLib) { const u = THREE.ShaderLib[k].uniforms; if (u && u.fogColor) u.fogShade = { value: FOG_SHADE }; }
  THREE.UniformsLib.fog.fogShade = { value: FOG_SHADE };
  THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('uniform vec3 fogPatch;', 'uniform vec3 fogPatch;\n  uniform vec4 fogShade;');
  // (the camera's own place in the shadow's picture, worked out where the vertex already has the shadow's matrix)
  THREE.ShaderChunk.shadowmap_pars_vertex = THREE.ShaderChunk.shadowmap_pars_vertex.replace('uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];', 'uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];' + (isTouch ? '' : '\n\t\tvarying vec3 vFogShadeCam;\n\t\t#define FOG_SHADE_V'));
  THREE.ShaderChunk.fog_vertex = THREE.ShaderChunk.fog_vertex.replace('vFogDepth = - mvPosition.z;', 'vFogDepth = - mvPosition.z;\n\t#ifdef FOG_SHADE_V\n\tvFogShadeCam = ( directionalShadowMatrix[ 0 ] * vec4( cameraPosition, 1.0 ) ).xyz;\n\t#endif');
  THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replace('varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];', 'varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];' + (isTouch ? '' : '\n\t\tvarying vec3 vFogShadeCam;\n\t\t#if defined( SHADOWMAP_TYPE_PCF )\n\t\t#define FOG_SHADE_OK\n\t\t#endif'));
  THREE.ShaderChunk.fog_fragment = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );', `vec3 fogCol = fogColor, fsAdd = vec3( 0.0 ), fsCloud = vec3( 1.0 );
  #ifdef FOG_SHADE_OK
  if ( fogShade.x > 0.0 ) {
    float fsLen = length( vFogView ), fsReach = min( 1.0, fogShade.y / max( fsLen, 1.0 ) );
    vec3 fsA = vFogShadeCam, fsB = vDirectionalShadowCoord[ 0 ].xyz / vDirectionalShadowCoord[ 0 ].w;
    // (the steps stand on planes fixed in the world, 12 m apart across the camera's level heading, moved back by the
    // metres driven as the patchy fog's are (fogPatch.z): steps at shares of the way slid over the shadows as the car
    // went and the shade in front changed from frame to frame (Martin, 16 Dec 2026, with a recording on Toomemägi:
    // "make this shadow part a bit more smooth ... it sort of changes in front very quickly"). Each pixel of a 2 x 2
    // block has its planes 3 m after its neighbour's and reads the shadow a little to the side of theirs, and the four
    // are averaged below: 24 planes' worth and a softer shade for 6 reads (one pattern of offsets for every pixel drew
    // diagonal lines over the bright fog, he: "some diagonal lines seen best on very bright parts").)
    vec2 fsQ = mod( floor( gl_FragCoord.xy ), 2.0 );
    // (the steps are shells round the camera now, not planes across its heading: a plane's step along a way to the side
    // moved as the heading turned, so turning the car swept every read over the shadows and the patches changed at random,
    // while one heading showed the rays (Martin, 16 Dec 2026, with a recording: "if i turn the car there is lot of
    // movement of the patchy look and it seems random. however if i point it at just the right angle, I can see the
    // rays!"). A shell gives every way out of the camera the same reads whichever way it looks; the shells move back by
    // the metres driven as the planes did. Eight of them 9 m apart where six stood 12 m apart.)
    float fsC = 1.0, fsDeep = fsLen;
    // (on the middle graphics levels four shells 18 m apart, fogPatch.x 1: half the reads, the same reach; the night's
    // ideas, Martin 17 Dec 2026: "fewer fog-shadow shells mid rungs")
    float fsS = fogPatch.x > 0.5 ? 18.0 : 9.0;
    float fsZ0 = fsS * 0.25 * ( fsQ.x + 2.0 * fsQ.y ) + fsS * 0.125 - mod( fogPatch.z, fsS ), fsLit = 0.0, fsWs = 0.0;
    // (each step reads the shadow a little to the side, a disc of some 0.8 m across the sun's way turned a step at a time,
    // so the four pixels of a block and the six steps take 24 places of it: the leaves' fine dapple, a few centimetres
    // in the shadow's picture, read at 24 points along a way of 70 m, lit one pixel's way and not its neighbour's, and
    // the rays came out in blobs that broke off and picked up again (he, 16 Dec: "the path the light takes currently has
    // darker and lighter parts ... if it gets through the tree branches and leaves, then it goes until the next obstacle
    // or tarmac"). The light is the same all along the sun's own way in that picture, so a ray stays whole; what is
    // averaged is across it, at the size of a gap between crowns.)
    // (and the side reads a disc of some 2 m, a gap between crowns' width: the leaves' fine dapple read from 0.8 m
    // still came through as patches seen towards the sun, where a way crosses little of the shadow's picture)
    vec2 fsSide = ( fsQ - 0.5 ) * 1.6 * 2.0 / ( 2.0 * fogShade.y );
    // (no reads where nothing below would use them: a surface with under a hundredth of fog and no low cloud before it,
    // the road and the car within some 11 m, is left as it is by every line below (fsOn 0, lcA 0); the 2 x 2 block's
    // mean stays outside any branch, the reads alone are skipped. The night's optimizations, 16 Dec 2026.)
    float fsNeed = fogFactor >= 0.01 || lcA > 0.0 ? 1.0 : 0.0;
    for ( int i = 0; i < 8; i ++ ) {
      if ( fsS > 9.0 && i >= 4 ) break;
      float z = fsZ0 + fsS * float( i );
      float w = fsNeed * smoothstep( 0.0, 9.0, z ) * ( 1.0 - smoothstep( fogShade.y - 14.0, fogShade.y, z ) ) * clamp( ( fsDeep - z ) / fsS + 0.5, 0.0, 1.0 );
      if ( w <= 0.0 ) continue;
      vec3 c = mix( fsA, fsB, min( z / fsC / max( fsLen, 1.0 ), 1.0 ) );
      float fsAng = 0.785 * fsS / 9.0 * float( i );
      c.xy += mat2( cos( fsAng ), sin( fsAng ), - sin( fsAng ), cos( fsAng ) ) * fsSide;
      #ifdef USE_REVERSED_DEPTH_BUFFER
      c.z += 0.0015;
      #else
      c.z -= 0.0015;
      #endif
      bool fsIn = c.x > 0.0 && c.x < 1.0 && c.y > 0.0 && c.y < 1.0 && c.z < 1.0;
      float fsR = fsIn ? ${shadowRead('directionalShadowMap[ 0 ]', 'c')} : 1.0;
      fsLit += w * fsR;
      fsWs += w;
    }
    // (the 2 x 2 block's mean, from the differences the card has between its pixels anyway; in uniform flow)
    fsLit -= dFdx( fsLit ) * ( fsQ.x - 0.5 );
    fsLit -= dFdy( fsLit ) * ( fsQ.y - 0.5 );
    fsWs -= dFdx( fsWs ) * ( fsQ.x - 0.5 );
    fsWs -= dFdy( fsWs ) * ( fsQ.y - 0.5 );
    float fsOn = step( 0.01, fogFactor );
    float fsN = max( fogNear, 0.0 ), fsW = clamp( ( fsReach * fsLen - fsN ) / max( min( fsLen, floor( fogFar ) ) - fsN, 1.0 ), 0.0, 1.0 );
    // (the fog in the shade darker, and towards the sun the lit air between the shadows a touch brighter, as fog
    // throws the light on forwards: how far the way leans to the sun from the shadow's depth along it, fogShade.z m a unit)
    float fsL = fsWs > 0.01 ? fsLit / fsWs : 1.0, fsL0 = fsL;
    fsL = mix( fsL, smoothstep( 0.05, 0.95, fsL ), 0.5 );
    // (rays from contrast: the sun's light the air throws is shown where shade lies along the way, so a gap between
    // crowns stands as a ray and an open road, lit all along, keeps its plain haze; he, 16 Dec: "if i crank the shadows
    // up, then through the trees it is nice, however if i get out of the trees it makes for ultra bright elements")
    // (by the mean's shade, smoothly: the least lit of six reads was all or nothing pixel by pixel and cut the rays)
    float fsCt = smoothstep( 0.02, 0.3, 1.0 - fsL0 ), fsSun = clamp( ( fsA.z - fsB.z ) * fogShade.z / max( fsLen, 1.0 ), 0.0, 1.0 );
    // The same shade and light in the other fog (he, of the fog shadows: "has the fog effect i was looking for for the
    // patchy fog part and basically for all fog ... move it to other fog"): the patchy fog's clouds (the share of this
    // pixel's fog they added) and the low clouds take it by how much of their way lies within the shadow's reach, not
    // by the haze's share there, and the rays stand out more in them.
    float fsMul = 0.5 * fsSun * fsSun * fsSun * fsL * mix( 0.3, 1.0, fsCt ) - 0.4 * ( 1.0 - fsL );
    // (a soft ceiling on the brightening: up to two thirds more at most however far the slider goes; the shade is as it was)
    float fsUp = fsOn * fogShade.x * fsW * fsMul, fsUc = fogShade.x * fsReach * fsMul;
    fogCol *= 1.0 + ( fsUp > 0.0 ? 0.65 * fogShade.w * ( 1.0 - exp( - fsUp / 0.65 ) ) : fsUp );
    fsCloud = vec3( 1.0 + ( fsUc > 0.0 ? 0.65 * fogShade.w * ( 1.0 - exp( - fsUc / 0.65 ) ) : fsUc ) );
    // (and the sun's light the lit air between the shadows throws towards the camera, added whatever the haze's own
    // thickness there, so the gaps between the crowns stand as rays in front of what is behind them: by how much of the
    // way within the reach is lit, more towards the sun, warm)
    float fsPh = 0.15 + 0.85 * fsSun * fsSun * fsSun;
    fsAdd = fsOn * fogShade.x * fsPh * fsL * min( fsLen, fogShade.y ) / fogShade.y * mix( fogColor, vec3( 1.0, 0.8, 0.55 ), 0.5 );
    fsAdd *= ( 1.0 + 1.5 * lcA * fsReach ) * mix( 0.12, 1.0, fsCt );
    // (and a soft ceiling: the added light eases towards 0.4 a channel, so a strong slider never burns a frame white)
    fsAdd = 0.4 * fogShade.w * ( 1.0 - exp( - fsAdd / 0.4 ) );
  }
  #endif
  gl_FragColor.rgb = mix( mix( gl_FragColor.rgb, fogCol, fogFactor ), lowCol * fsCloud, lcA ) + fsAdd;`);
}
if (newSky && !SKY_KEPT && HAZE) parts[CITY].hazeBySun();      // (the haze's colour by the way one looks, as the new sky behind it)
// The low clouds' values for this frame (src/lowcloud.js): the wind's clock, and the ground under the camera eased over
// some twenty seconds, so the layer keeps its height over the land and does not ride every hump with the car
let lowGround = NaN, lowT = 0;
function lowCloudPut() {
  // (the clouds' own pass where a computer's rung keeps the effects and its noise is made: LOW_AT.z 2 tells the
  // surfaces' and the sky's lines to leave theirs out; until the noise is ready the layer stands as before)
  if (cloudPass) {
    const on = lowFx && (LOW.x > 0 || LOW_AT.w > 0) && cloudPass.ready;
    cloudPass.on = on; LOW_AT.z = on ? 2 : lowFx ? 1 : 0;
    if (on) { cloudPass.sunL.copy(lights.sunOffset); cloudPass.sunV.copy(sunWay); cloudPass.lights = lights; }
  }
  if (skyClouds) LOW_AT.z = 2;      // (the sheets draw them: the surfaces' and the sky's lines leave theirs out)
  const now = performance.now() / 1000;
  LOW_AT.x = now % 4000;
  const c = camera.position;
  if (world?.ready(c.x, c.z)) {
    const g = world.heightAt(c.x, c.z);
    // (up a road the layer comes along within some 6 s and the camera never stands over 5 m above the eased ground: at
    // 20 s a climb took the car up into the layer's floor, a thin line driven into all of a sudden; down a slope it
    // stays slow, so the layer does not ride every hump with the car. He, 16 Dec: "low cloud height might not take into
    // account the elevation of the road ... might feel odd to ride into the very thin line all of a sudden")
    if (!Number.isFinite(lowGround)) lowGround = g;
    else { lowGround += (g - lowGround) * Math.min(1, Math.max(0, now - lowT) / (g > lowGround ? 6 : 20)); if (g - lowGround > 5) lowGround = g - 5; }
    LOW_AT.y = lowGround;
  }
  lowT = now;
}
let fogShadeOn = false;
// The sky's part of the fog shadows (src/world/sky.js FSKY): the same strength, reach and shadow picture as the
// surfaces' fog lines, and the haze's share within the reach as fog_fragment's fsW has it for a far surface.
// (is the sun's shadow drawn, its picture there to be read? Not while it rests under its rung: `rest` in src/quality.js)
const sunShade = () => lights.sun.castShadow && renderer.shadowMap.enabled && !gfx.rests;
function skyRaysPut() {
  if (!SKY_RAYS) return;
  const u = sky.material.uniforms, sh = lights.sun.shadow, map = sh.map?.depthTexture;
  const on = FOG_SHADE.x > 0 && sunShade() && map && scene.fog;
  u.fsSky.value.x = on ? FOG_SHADE.x : 0;
  if (!on) return;
  const n = Math.max(scene.fog.near, 0), f = Math.floor(scene.fog.far);
  u.fsSky.value.set(FOG_SHADE.x * FOG_SHADE.w, FOG_SHADE.y, FOG_SHADE.z, Math.min(1, Math.max(0, (FOG_SHADE.y - n) / Math.max(f - n, 1))));
  u.fsMap.value = map; u.fsMat.value = sh.matrix; u.fsPatch.value = FOG_PATCH; u.fsCol.value = scene.fog.color;
}
// The mists' and the low clouds' light from the sun's rays (src/world/mistlight.js; Martin, 17 Dec 2026): the shadow
// picture and its matrix as the sky's rays have them, how much the shade darkens and the light the rays add, by SUN RAYS.
function mistLightPut() {
  if (!groundMist && !midMist && !skyClouds) return;
  const u = MIST_LIGHT, sh = lights.sun.shadow, map = sh.map?.depthTexture, r = sunRays ? sunRays.amount : 0;
  const read = r > 0 && !isTouch && sunShade() && !!map;
  u.mlOn.value.set(0.55 * Math.min(1, r), 0.65 * r, read ? 1 : 0, 0.6 / (2 * Math.max(1, sh.camera.right)));
  if (read && !MOVING_PIC) { u.mlMap.value = map; u.mlMat.value = sh.matrix; }      // (else the crowns' picture is read: src/rays)
}
// The sun's light where it lands (src/world/terrain.js DAPPLE): the dapple on a computer with the sun's shadow, the clouds'
// shadows everywhere the low clouds are; both by SUN RAYS (`?dapple=0` neither).
const dappleSun = new THREE.Vector3(), DAPPLE_ON = params.get('dapple') !== '0', dappleK = { d: 1, c: 1, car: 0 };      // (the look's `dapple` SUN DAPPLE and `cshade` CLOUD SHADOWS, and `cdapple` CAR SUN DAPPLE: the same on the cars' paint, CAR_DAPPLE in src/reflect.js, 0 as it was)
function dapplePut() {
  const r = sunRays && DAPPLE_ON ? Math.min(1.5, sunRays.amount) : 0, sh = lights.sun.shadow, u = DAPPLE.on.value;
  const read = r > 0 && !isTouch && sunShade();
  const clouds = r > 0 && dappleK.c > 0 && skyClouds?.mesh.visible ? 1 : 0;
  u.set(read ? 0.7 * r * dappleK.d : 0, 1 / (2 * Math.max(1, sh.camera.right)), clouds ? Math.min(0.85, Math.min(0.55, 0.4 * r) * dappleK.c) : 0, 0);
  if (TREE_PIC) TREE_SHADE.sun.value.w = 0.7 * r * dappleK.d;          // (the woods' shadows as one picture, Rapla: a phone's too)
  CAR_DAPPLE.value.set(read ? 0.7 * r * dappleK.car : 0, u.y, 2 / Math.max(1, sh.camera.far - sh.camera.near), 0);
  if (clouds) { dappleSun.copy(lights.sunOffset).normalize(); skyClouds.shadows(DAPPLE.sh.value, camera.position, dappleSun); }
}
// (where the shade on the cars' paint reads the sun's shadow picture, CAR SHADE DIM: 1.2 m round a point, 2 m deep)
function carAOPut() {
  const sh = lights.sun.shadow;
  CAR_AO.value.z = 0.6 / Math.max(1, sh.camera.right); CAR_AO.value.w = sunShade() ? 2 / Math.max(1, sh.camera.far - sh.camera.near) : 9;      // (a shadow that rests: read from before everything, lit)
}
const fogShadePut = () => { FOG_SHADE.x = HAZE && FSHADOW.on && fogShadeOn ? FSHADOW.value : 0; };
// the haze of the place round (x, z) for this frame's camera, once a frame
// The patchy fog's steps stand on planes across the camera's level heading that stay where they are as the camera goes
// forward: the metres it went along its heading since the last frame move them back (FOG_PATCH.z, kept under 72, a
// whole number of every step that reads it: under 24 the 9 m shells jumped 6 m each 24 m driven, 17 Dec 2026). Read
// off the world's coordinates in the program instead, a turn of half a degree two or three kilometres from the map's
// middle swept them a whole step (Martin, 16 Dec 2026, on Toomemägi: "some blinking happening").
function fogOdo() {
  const p = camera.position, e = camera.matrixWorld.elements, hl = Math.hypot(e[8], e[10]) || 1;
  if (fogWas) {
    const dx = p.x - fogWas.x, dz = p.z - fogWas.z;
    if (dx * dx + dz * dz < 2500) FOG_PATCH.z = (((FOG_PATCH.z - (dx * e[8] + dz * e[10]) / hl) % 72) + 72) % 72;
    fogWas.x = p.x; fogWas.z = p.z;
  } else fogWas = { x: p.x, z: p.z };
}
function placeHaze(x, z) {
  if (!HAZE) return;
  lowCloudPut();
  fogOdo();
  { const c = lights.sun.shadow.camera; FOG_SHADE.y = sunBox.reach; FOG_SHADE.z = c.far - c.near; }      // (the fog shadows' reach and depth)
  if (SHADE_PAT) { if (temporal?.on) turned(SHADE_PAT, ++shadePatNo & 63); else Object.assign(SHADE_PAT, unturned()); }
  if (SOFT_FAR) { SHADE_SOFT.x = SHADE_PAT ? 0 : (SHADE_SOFT.x + 0.618034) % 1; SHADE_SOFT.y = temporal?.on ? northLook.soft : 0; SHADE_SOFT.z = 1 / FOG_SHADE.z; }
  const smooth = (k) => { k = Math.min(1, Math.max(0, k)); return k * k * (3 - 2 * k); };
  const e = HAZE.town ? 0 : smooth((Math.hypot(x - HAZE.x, z - HAZE.z) - HAZE.r0) / (HAZE.r1 - HAZE.r0));
  const near = HAZE.at[0] + (HAZE.away[0] - HAZE.at[0]) * e;
  const own = HAZE.at[1] + (HAZE.away[1] - HAZE.at[1]) * e;
  hazeEnd = Math.max(own, (HAZE.keep || 0) * (1 - e));      // (the look's haze2: far things kept to there, thinly)
  hazeKnee = hazeEnd > own ? Math.min(hazeEnd * 0.96, own * Math.max(0.6, 1 + 0.5 * (1 - HAZE_BACK.amt) * HAZE_BACK.at)) : 0;
  const c = camera.position, up = world?.ready(c.x, c.z) ? smooth((c.y - world.heightAt(c.x, c.z) - 15) / 55) : 0;
  scene.fog.near = near + (Math.max(near, HAZE.high[0]) - near) * up;
  hazeNow = hazeEnd + (Math.max(hazeEnd, HAZE.high[1]) - hazeEnd) * up;
  // (a fog that is all round, the look's `mist`: the haze's beginning put behind the camera, so that much of it lies
  // over what is right before it too; thinner for a camera high over the ground, as the haze is)
  if (MIST.value > 0) { const m = Math.min(0.9, MIST.value * (1 - up) * (1 + (HAZE_BACK.amt - 1) * HAZE_BACK.at)); scene.fog.near = Math.min(scene.fog.near, -m * hazeNow / (1 - m)); }
  scene.fog.near = Math.floor(scene.fog.near) + Math.min(0.95, FAR_TONE.value);
  fitFar();
}
// The look's values by name, for trying them out (Martin, 14 Dec 2026: "can the effects be even made stronger?"): the
// address takes them (?set=glow:0.9,haze1:400) and ?tune=1 puts sliders for them on the screen, which write that same
// line to send back (src/tune.js, loaded only then). The finish's own (LOOKS in src/look.js), the haze at the track
// from and to (m), the tarmac's sheen and sun streak (SHEEN in src/world/terrain.js).
const SHEEN_ON = LIGHT_LOOK && params.get('sheen') !== '0';      // (Tartu's trial too: the dry gloss alone, see WET_ON)
// (the film, the dew and the damp: the tracks' own; Tartu's looks have none, Martin: "dampness actually is out of the question")
const WET_ON = SHEEN_ON && !RICH_TOWN && !HML && !BORN_NEW;      // (Ahvenisto has no damp picture yet: a dry road, 20 Dec 2026)
//       // (nor Tallinn's, which is Tartu's)
// (but the thin mirror over the tarmac, on the racing line, broken by stones and in broad patches is Tartu's too: he, 15 Dec
// 2026 late, "i would like to bring the mirroring to the road too ... tarmac mirror (thin), mirror on the racing line, mirror
// patchiness (broad)"; a dry road's mirror, the same lines in the ground's program the tracks' film is)
const FILM_ON = SHEEN_ON;
// (and how strongly a car's paint and glass show the place round it, src/reflect.js: 1 as much light as is there)
// (phones too since the evening of 14 Dec, Martin: "Car reflections on phone?": a lighter look round there, REFLECT_PHONE below)
// (and Tartu's trial since the evening of 15 Dec, Martin: "i think mirroring would be the next major step?": the cars'
// paint and glass mirror the streets, as at the tracks)
const REFLECT_ON = LIGHT_LOOK && !xlow && params.get('reflect') !== '0';
// (what the paint mirrors on a level without the look round: the trees and houses that stand round the car, src/skyline.js. The look's light
// form has that alone, STILL_MIRROR. Not Riga, whose look is still being made)
const SKYLINE_ON = !RIGA && params.get('skyline') !== '0', STILL_MIRROR = LEAN && SKYLINE_ON && params.get('reflect') !== '0';
// the water a clear mirror, not the vaporwave violet (createWater in src/world/scenery.js; Martin, 15 Dec 2026: on the
// pages with the richer look, "no water tags needed actually"; ?water=1 tries it on any other page): it reads the
// scene's environment, where the look round above is kept up the picture as seen from where that round was taken
// (`envAt`, set after each frame's look), and on a computer the true mirror below (src/world/watermirror.js)
const WATER_CLEAR = LIGHT_LOOK || params.get('water') === '1';
const MIRROR = { value: 2 };
// (and in the towns' looks the houses' windows mirror the street too, src/glass.js; he, 16 Dec 2026: "tartu windows and
// glass to mirror as well?", and of Tartu's look "make sure that this approach is used in tallinn as well"; the look's
// `glass`, ?glass=0 without; lines in the plain material's program, made before any is)
const GLASS_ON = REFLECT_ON && (RICH_TOWN || EE_MORE) && params.get('glass') !== '0';
if (EE_MORE) GLASS_MORE.value.set(0.004, 0.014, PARNU || RAPLA ? 4.5 : 1.2);
if (GLASS_ON) glassMirror({ env: DAMP.env, prev: ENV_FADE.prev, fade: ENV_FADE.k, gain: DAMP.gain });
wallsAlong();      // (and a plain wall is not one tone from end to end: src/world/alongwall.js, ?alongwall=0 without; after the windows' hook, which it goes round)
// (in a hall one drives into the car has a room's warm light from above, src/cars/roomlight.js; ?roomlight=0 without. Its lines go before carFacing's, whose shares count for the lamps too)
const ROOM_LIGHT = (REFLECT_ON || STILL_MIRROR) && params.get('roomlight') !== '0';
if (ROOM_LIGHT) roomLight();
// (and how much of it by the way a surface faces on the car: the side windows less, the boot lid and tail lamps more,
// carFacing in src/reflect.js; ?facing=0 every surface alike. Lines in three.js's own chunks, before any program is made)
if (REFLECT_ON && params.get('facing') !== '0') carFacing({ side: +(params.get('carside') ?? CAR_FACING.side), rear: +(params.get('carrear') ?? CAR_FACING.rear), rglass: +(params.get('rglass') ?? CAR_FACING.rglass), low: +(params.get('carlow') ?? CAR_FACING.low), back: params.get('carback') !== '0', road: params.get('carroad') === '0' ? 0 : params.get('roadpar') === '0' ? 1 : 2, cut: params.get('rroadcut') !== '0', dapple: !isTouch && params.get('cdapple') !== '0' });
// (the road in the car's back: the look's `rroad`, REAR ROAD MIRROR, CAR_ROAD in src/reflect.js; 1 as before)
const ROAD_KEY = { rroad: 'x', sroad: 'y', froad: 'z', topsky: 'w' };
const CAR_ROAD_ON = REFLECT_ON && params.get('facing') !== '0' && params.get('carroad') !== '0';
// (the paint and the standing water fade from the round before to the new one, so half as many rounds look as smooth:
// five a second on a computer, ENV_FADE in src/reflect.js; ?mirrorfade=0 ten rounds a second and no fade. Martin's Mac
// in fullscreen, 15 Dec 2026: smooth only with the far trees, the mirror and the wet ground all lighter)
// Phones too since 18 Dec 2026 (Martin, of his phone: "phone mirror fades (on tarmac, walls, glass and cars) ... seems jumpy
// from one mirror frame to another"; a phone never had it, its two pictures left no round before to fade from): a third
// picture of 256 pixels (about 4 MB on its card) and a second read of the environment where a surface mirrors it.
const MIRROR_FADE = (REFLECT_ON || STILL_MIRROR) && params.get('mirrorfade') !== '0' && !['0', '2'].includes(params.get('mirrorspread')) && !params.get('mirrortest');
if (MIRROR_FADE) envFade();
if (ROOM_LIGHT) roomLightHook();
// (the player's car wet from the damp track and dirty from the supermoto gravel, the garage cleans it: src/cars/carwet.js;
// ?carwet=0 without. Lines in three.js's chunks too, so after the two above and before any program is made)
// (the wood's floor carried out to the track: Rapla's woods round the laps, Pirita-Kose's; src/world/rpl/woodfloor.js)
const WOOD_FLOOR = (RAPLA && RICH && params.get('undergrowth') !== '0' && params.get('woodfloor') !== '0') || TRACK_WOODS;
const CARWET_ON = RICH && params.get('carwet') !== '0';      // (Rapla, and the Audru circuit's trial: its rallycross gravel dirties it)
if (CARWET_ON) carWetShader();
// (the cars' contact shading and their paint's sky light and mirror less in shade, CAR SHADING and CAR SHADE DIM:
// src/cars/carao.js; the hook wrapped after the two above, before any program is made; ?carao=0 without)
carAOShader();
// (the player's own car alone takes the shading, Martin, 20 Dec 2026: "disable them perhaps on other cars ... just to make
// sure not much cost". A modelled car is baked here, about 60 ms in the garage; a scanned body in the work queue when it
// is on, glbbody.js; the lines work only inside this car's box, src/cars/carao.js)
const CAR_AO_ON = !/[?&]carao=0/.test(location.search);
function ownCarAO(m) {
  carAOBox(null);
  if (!CAR_AO_ON || !m?.group) return;
  m.ownAO = true;
  if (m.ready) return;                               // (a scanned body to come: baked as it goes on)
  try { bakeCarAO(m.group, { wheels: m.wheels }); carAOBox(m.group); } catch (e) { console.warn('car shading', e); }
}
{ const was = scene.onBeforeRender; scene.onBeforeRender = function (...a) { was.apply(this, a); if (CAR_AO_ON) carAOFrame(model?.group); }; }
// (Pärnu: dry off the circuit's tarmac, a little from the wet grass, a third of the rallycross's dust; Martin, 20 Dec 2026)
// (Finland dry everywhere, ChatGPT's plan of 21 Dec 2026, #2274: the tarmac and the evening's film leave the car dry there too)
const carWet = CARWET_ON ? createCarWet(PARNU ? { dryTarmac: true, dust: 0.35 } : HML || BORN_NEW ? { dryTarmac: true } : undefined) : null;
if (carWet) { const was = scene.onBeforeRender; scene.onBeforeRender = function (...a) { was.apply(this, a); carWet.frame(model); }; }
// (rounds a second: four with the fade, Martin, the same evening: "the fade and fewer rounds work really good. perhaps it can
// even be dropped from 5 to 4?")
const MIRROR_PACE = isTouch ? 6 : MIRROR_FADE ? 4 : 10;
// (the damp patches off the racing line and the puddles in the grass, DAMP in src/world/terrain.js: the look's `damp`,
// `?damp=0` without; its picture of 512 pixels comes once, at the page's start, and goes to the card as pictures do)
const DAMP_ON = WET_ON && params.get('damp') !== '0';
const DAMP_V = { value: 1 };
const DUSK = { value: 0, sun: lights.sun.intensity, hemi: lights.hemi.intensity, sunK: 1, hemiK: 1, north: 1 };      // (north: what the northern lights leave of the sky's even light, src/north)
const duskPut = () => { lights.sun.intensity = DUSK.sun * DUSK.sunK * (1 - DUSK.value); lights.hemi.intensity = DUSK.hemi * DUSK.hemiK * DUSK.north * (1 - DUSK.value); };
// (and the blurred level the water reads where a lamp is taken out of its mirror is written with less of `mirror`
// than the sharp one, src/reflect.js: `soft` brings it level)
// (the environment is written at the paint's strength, so everything else that reads it, the water, the pools and the
// houses' windows, takes it back by 1 / mirror; held at 0.2 that left the windows at half and less of themselves under a
// low CAR PAINT MIRRORS, Martin, 16 Dec 2026: "car paint mirror impacts some houses aswell?"; the slider stops at 0.02)
// (by what the picture shown holds, not by the slider: `strength` in src/reflect.js)
const HELD = { by: null, m: NaN };
const poolGain = () => { const m = HELD.m = Math.max(0.02, HELD.by ? HELD.by.strength : MIRROR.value); DAMP.gain.value = WATER_GAIN.value = REFLECT_ON || STILL_MIRROR ? 1 / m : 1; DAMP.soft.value = REFLECT_ON || STILL_MIRROR ? m / (1 + (m - 1) * 0.4 * (1 - 4 / Math.max(5, (scene.environment?.mipmaps?.length || 9) - 1))) : 1; };
poolGain();
// (and the water the wheels throw up where it stands, src/world/rpl/splash.js; ?splash=0 without; it asks the damp
// picture of the place, DAMP_PIC: Rapla's kart track and gravel, the Audru circuit's tarmac and grass)
// (its spray in the low mists' colour and light; ?spraylight=0 one pale tint as before)
const SPRAY_LIGHT = LIGHT_LOOK && params.get('spraylight') !== '0' ? { mist: MIST_COL, sun: sunDirection() } : {};
const splash = DAMP_ON && RICH && params.get('splash') !== '0' ? createRaplaSplash(scene, { phone: isTouch, ...SPRAY_LIGHT }) : null;
// (and a car going into a river, a lake or a pond throws up a splash in every city, Martin 17 Dec 2026: the same points
// and program, a page without the track's water a small pool of them of its own, made with the page and hidden, so
// its program is built with the rest; `waterPlunge` below)
const plunges = splash || (params.get('splash') !== '0' ? createRaplaSplash(scene, { phone: isTouch, plain: true, rain: RAIN, ...(RAIN ? SPRAY_LIGHT : {}) }) : null);
// (Riga after rain: the lamps' streaks on the wet stones, src/world/wetstreaks.js, and a rainbow across from the sun, src/sky/rainbow.js; ?streaks=0, ?bow=0 without)
const NO_HEADS = () => [];
const wetStreaks = RAIN && wetMirror && params.get('streaks') !== '0' ? parts[CITY].createWetStreaks(scene, { phone: isTouch }) : null, rainbow = (RAIN || PLAIN_SKY?.bow) && params.get('bow') !== '0' ? parts[CITY].createRainbow(scene, sunWay) : null;
// (Riga's air and light, what drifts, steams and shines there, its sliders with it: src/world/riga/ambience.js; and under the northern lights of Helsinki and
// Hämeenlinna the steam of their drains, covers and chimneys and the mist on their water: src/north/air.js; ?ambience=0 without)
const ambience = (RIGA || NORTH || EE_MORE) && LIGHT_LOOK && params.get('ambience') !== '0' ? parts[CITY].createAmbience(scene, { air: streetAir, jobs, warmer, mist: MIST_COL, sunWay, streaks: wetStreaks, phone: isTouch, clunk: (kind, level) => audio.cover?.(kind, level) }) : null;
// (its own picture for each track: Rapla's kart track 512 px over 320 m, the Audru circuit's 1024 over 800,
// tools/race/rapla-damp.py and tools/race/audru-damp.py)
// (Tallinn's, the same kind as Tartu's: where the Pirita-Kose lap's line and the velodrome's are worn, 2048 by 1024 px over
// 2432 by 1216 m, the lap and the velodrome inside it, `asp` the picture's height to its width; tools/race/pirita-gloss.py)
// (Helsinki's: the Thunder circuit's, whose worn line mirrors a little less, tools/hel/thunder/gloss.py; the rest of the city as it was)
const DAMP_PIC = HEL ? { url: `${DATA}thunder-gloss.png`, x: 786, z: 7724, size: 1080 } : HML ? { url: `${DATA}ahvenisto-gloss.png`, x: -500, z: -110, size: 720, asp: 0.75 } : RICH_TALLINN ? { url: `${DATA}pirita-gloss.png`, x: -1125, z: -650, size: 2432, asp: 0.5 } : RICH_TARTU ? { url: `${DATA}toome-gloss.png`, x: 500, z: 2170, size: 1300 } : PARNU ? { url: `${DATA}audru-damp.png`, x: -335, z: -190, size: 800 } : { url: `${DATA}kart-damp.png`, x: -110, z: -190, size: 320 };
// (Tartu's is no damp: only where the Toomemägi lap's line is worn, so the gloss can be less there, the look's lgloss;
// tools/race/toome-gloss.py; nothing of it is damp, its strength 0)
// (not on an iPhone or a phone under 6 GB: 5.6 MB on the card and the picture again on the page, for a gloss a little less
// on one lap's worn line; Martin, 19 Dec 2026, after an iPhone 13 reloaded on an ERM jump: "trim the look on iphones";
// an iPhone of the 14 Pro's and later sizes keeps it, src/iphone.js)
const LINE_PIC = SHEEN_ON && (RICH_TOWN || HML || HEL) && params.get('lgloss') !== '0' && (!tightPhone || NEW_IPHONE || params.get('lgloss') === '1');
if (DAMP_ON || LINE_PIC) new THREE.TextureLoader().load(DAMP_PIC.url, (t) => {
  t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  sendTex(t);
  splash?.water(t.image);
  DAMP.tex.value = t; DAMP.rect.value.set(DAMP_PIC.x, DAMP_PIC.z, 1 / DAMP_PIC.size, DAMP_ON ? DAMP_V.value : 0); DAMP.asp.value = 1 / (DAMP_PIC.asp || 1);
});
const northLook = (NORTH || EE_MORE) && LIGHT_LOOK ? parts[CITY].NORTH_LOOK : null;      // (the northern lights' own values, src/north/index.js)
const lookGet = (k) => (newSky?.has(k) ? newSky.get(k) : ambience?.has(k) ? ambience.get(k) : northLook && k in northLook ? northLook[k] : k === 'wetk' ? wetMirror?.strength : k === 'leafy' ? lampLight?.strength : k === 'clworld' ? worldLamps?.k : k === 'wets' ? wetMirror?.streak : k === 'rwear' || k === 'rpaint' || k === 'rwater' ? roadWorn?.get(k) : k === 'wleaf' ? (RAIN ? LEAVES.value : undefined) : k === 'litwin' ? (RIGA ? LIT.value : undefined) : k === 'rooms' || k === 'wear' ? (ROOMS ? ROOM.uRooms.value[k === 'rooms' ? 'x' : 'w'] : undefined) : k === 'along' ? (ALONG ? WALL_ALONG.value : undefined) : k === 'bow' ? rainbow?.k : k === 'cshadow' ? carShade?.k : k === 'clights' ? carLights?.k : k === 'clrays' ? carLights?.rays : k === 'clstone' ? carLights?.stones : k === 'stone' ? (STONE_3D ? stoneDepth.k : undefined) : k === 'pfilm' ? (FILM_ON && !RIGA ? PAVE_FILM.value : undefined) : k === 'feet' ? (GROUND_FEET ? FEET.value : undefined) : k === 'corner' ? (temporal?.corner ? cornerK.shade : undefined) : k === 'airsun' ? (temporal?.corner ? cornerK.air : undefined) : k === 'carao' ? CAR_AO.value.x : k === 'carlow' ? carAOLow() : k === 'carshade' ? CAR_AO.value.y : k === 'haze0' ? HAZE && HAZE.at[0] / HAZE_K : k === 'haze1' ? HAZE && HAZE.at[1] / HAZE_K : k === 'haze2' ? HAZE && HAZE.keep / HAZE_K : k === 'gloss' || k === 'streak' ? (SHEEN_ON ? SHEEN[k].value : undefined) : k === 'lamps' ? (LIGHT_LOOK ? LAMPS.value : undefined) : k === 'rain' ? (RAIN ? DAMP.rain.value : undefined) : k === 'damp' ? (DAMP_ON ? DAMP_V.value : undefined) : k === 'film' || k === 'rough' || k === 'patch' || k === 'line' ? (FILM_ON ? DAMP[k].value : undefined) : k === 'dew' ? (WET_ON ? DAMP.dew.value : undefined) : k === 'glass' ? (GLASS_ON ? GLASS.value : undefined) : k === 'sunh' ? (LIGHT_LOOK ? SUN_H.value : undefined) : k === 'glasso' ? (GLASS_ON ? GLASS_OTHER.value : undefined) : k === 'puddle' ? (DAMP_ON ? DAMP.pud.value : undefined) : k === 'pudamt' ? (DAMP_ON ? DAMP.pudn.value : undefined) : k === 'dewamt' ? (WET_ON ? DAMP.dewn.value : undefined) : k === 'lgloss' ? (DAMP_ON || LINE_PIC ? DAMP.lgloss.value : undefined) : k === 'drycap' ? (DRY_CAP ? DAMP.dryk.value : undefined) : k === 'filmg' ? look?.values.film : k === 'gravel' ? (DAMP_ON ? DAMP.grav.value : undefined) : k === 'gpatch' ? (SHEEN_ON ? DAMP.gpat.value : undefined) : k === 'fdark' ? (LIGHT_LOOK ? FOG_DARK.value : undefined) : k === 'fsat' ? (LIGHT_LOOK ? FOG_SAT.value : undefined) : k === 'bhaze' ? (HAZE_BACK.on ? HAZE_BACK.amt : undefined) : k === 'bcool' ? (HAZE_BACK.on ? HAZE_BACK.cool : undefined) : k === 'fgrain' ? (LIGHT_LOOK ? FOG_GRAIN.value : undefined) : k === 'dusk' ? (LIGHT_LOOK ? DUSK.value : undefined) : k === 'mirror' ? (REFLECT_ON ? MIRROR.value : undefined) : k === 'rroad' || k === 'sroad' || k === 'froad' || k === 'topsky' ? (CAR_ROAD_ON ? CAR_ROAD.k.value[ROAD_KEY[k]] : undefined) : k === 'amber' ? (LIGHT_LOOK ? sky.material.uniforms.uAmber.value : undefined) : k === 'cloud' ? (CLOUDS ? sky.material.uniforms.uCloud.value : undefined) : k === 'srays' ? sunRays?.amount : k === 'crays' ? sunRays?.cloudAmount : k === 'mrays' ? sunRays?.mistAmount : k === 'dapple' ? (SHEEN_RICH ? dappleK.d : undefined) : k === 'cdapple' ? (SHEEN_RICH ? dappleK.car : undefined) : k === 'cshade' ? (SHEEN_RICH ? dappleK.c : undefined) : k === 'fslit' ? (HAZE && FSHADOW.on ? FOG_SHADE.w : undefined) : k === 'dust' ? motes?.amount : k === 'speck' ? motes?.speck : k === 'leaves' ? motes?.leaves : k === 'gmist' ? groundMist?.amount : k === 'gmsize' ? groundMist?.size : k === 'gmwide' ? groundMist?.wide : k === 'gmmid' ? midMist?.amount : k === 'gmmidh' ? midMist?.lift : k === 'gmmidv' ? midMist?.spread : k === 'gmmidsz' ? midMist?.size : k === 'mist' ? (HAZE ? MIST.value : undefined) : k === 'ftone' ? (HAZE ? FAR_TONE.value : undefined) : k === 'lowc' ? (LOW_ON ? LOW.x : undefined) : k === 'lowh' ? (LOW_ON ? LOW.y : undefined) : k === 'lowt' ? (LOW_ON ? LOW.w : undefined) : k === 'highc' ? (LOW_ON ? LOW_AT.w : undefined) : k === 'lowsat' ? (LOW_ON ? LOW_SAT.value : undefined) : k === 'mdark' ? (groundMist ? MIST_DARK.value : undefined) : k === 'msat' ? (groundMist ? MIST_SAT.value : undefined) : k === 'fshadow' ? (HAZE && FSHADOW.on ? FSHADOW.value : undefined) : k === 'dof' || k === 'lenstype' || k === 'btone' || k === 'bgrain' || k === 'bgsize' || k === 'droad' || k === 'dahead' || k === 'dside' ? (HAZE ? look?.values[k] : undefined) : k === 'autumn' ? (CROWNS ? TREE_LOOK.uAutumn.value : undefined) : k === 'bare' ? (CROWNS ? TREE_LOOK.uBare.value : undefined) : k === 'tcon' ? (CROWNS ? TREE_LOOK.uCon.value : undefined) : k === 'tsat' ? (CROWNS ? TREE_LOOK.uTSat.value : undefined) : k === 'tfit' ? (CROWNS ? TREE_LOOK.uTFit.value : undefined) : k === 'wfloor' ? (WOOD_FLOOR ? WOOD.open.value : undefined) : k === 'mfloor' ? (WOOD_FLOOR ? WOOD.field.value : undefined) : k === 'mgreen' ? (RICH_TARTU ? GREEN.amt.value : undefined) : k === 'mvary' ? (RICH_TARTU ? GREEN.vary.value : undefined) : look?.values[k]);
function lookPut(k, v) {
  newSky?.hand(k);      // (a theme's look on its way there lets go of what is set by hand: src/sky/themes.js)
  if (newSky?.has(k)) newSky.put(k, v);
  else if (northLook && k in northLook) northLook[k] = Math.max(0, v);
  else if (ambience?.has(k)) ambience.put(k, v);
  else if (k === 'haze0') HAZE.at[0] = Math.max(0, Math.min(v * HAZE_K, HAZE.at[1] - 20));      // (an older iPhone's share too, as its end's: from 220 m it would begin past that end)
  else if (k === 'haze1') HAZE.at[1] = Math.max(v * HAZE_K, HAZE.at[0] + 20);
  else if (k === 'haze2') HAZE.keep = Math.max(0, v * HAZE_K);
  else if (k === 'gloss' || k === 'streak') SHEEN[k].value = v;
  else if (k === 'mirror') { MIRROR.value = Math.max(0.02, v); poolGain(); }
  else if (ROAD_KEY[k]) CAR_ROAD.k.value[ROAD_KEY[k]] = Math.min(8, Math.max(0, v));
  else if (k === 'dusk') {
    // (a darker scene: he, 14 Dec 2026, "perhaps darkening the whole scene brings the fog, reflections etc a bit more
    // pop?": the sun's and the sky's light on things lowered, while what glows by itself, the sky, the fog's light and
    // what the pools and the paint mirror stay as they are)
    DUSK.value = Math.min(0.95, Math.max(0, v));
    duskPut();
  }
  else if (k === 'film' || k === 'dew' || k === 'rough' || k === 'patch' || k === 'line') DAMP[k].value = Math.max(0, v);
  else if (k === 'glass') GLASS.value = Math.min(4, Math.max(0, v));
  else if (k === 'glasso') GLASS_OTHER.value = Math.min(4, Math.max(0, v));
  else if (k === 'sunh') { if (LIGHT_LOOK) sunHeight(v); }
  else if (k === 'puddle') DAMP.pud.value = Math.max(0, v);
  else if (k === 'pudamt') DAMP.pudn.value = Math.min(1, Math.max(0, v));
  else if (k === 'lgloss') DAMP.lgloss.value = Math.min(1.5, Math.max(0, v));
  else if (k === 'filmg') look.set({ film: Math.min(1, Math.max(0, v)) });     // (the film grain's shape; `film` is the tarmac's thin mirror)
  else if (k === 'drycap') DAMP.dryk.value = Math.min(1, Math.max(0, v));     // (Finland's dry road cap, src/world/terrain.js DRY_CAP)
  else if (k === 'dewamt') DAMP.dewn.value = Math.min(1, Math.max(0, v));
  else if (k === 'gravel') DAMP.grav.value = Math.max(0, v);
  else if (k === 'gpatch') DAMP.gpat.value = Math.min(2, Math.max(0, v));        // (a gravel road's own life, 0 the plain gravel)
  else if (k === 'ftone') FAR_TONE.value = Math.min(0.95, Math.max(0, v));
  else if (k === 'lowc') { if (LOW_ON) LOW.x = Math.min(3, Math.max(0, v)); }
  else if (k === 'lowh') { if (LOW_ON) LOW.y = Math.min(120, Math.max(5, v)); }
  else if (k === 'lowt') { if (LOW_ON) LOW.w = Math.min(1, Math.max(0, v)); }
  else if (k === 'highc') { /* the high clouds are gone (16 Dec); an old line's value is left alone */ }
  else if (k === 'lowsat') { if (LOW_ON) { LOW_SAT.value = Math.min(2.5, Math.max(0, v)); fogPut(); } }
  else if (k === 'mdark') { if (groundMist) { MIST_DARK.value = Math.min(0.95, Math.max(0, v)); fogPut(); } }
  else if (k === 'msat') { if (groundMist) { MIST_SAT.value = Math.min(2.5, Math.max(0, v)); fogPut(); } }
  else if (k === 'fshadow') { FSHADOW.value = Math.min(3, Math.max(0, v)); fogShadePut(); }
  else if (k === 'fdark') { FOG_DARK.value = Math.min(0.95, Math.max(0, v)); fogPut(); }
  else if (k === 'fsat') { if (LIGHT_LOOK) { FOG_SAT.value = Math.min(1.5, Math.max(0, v)); fogPut(); } }
  else if (k === 'bhaze') HAZE_BACK.amt = Math.min(2, Math.max(0, v));
  else if (k === 'bcool') { HAZE_BACK.cool = Math.min(1, Math.max(0, v)); fogPut(); }
  else if (k === 'fgrain') { FOG_GRAIN.value = Math.max(0, v); look?.set({ fogGrain: FOG_GRAIN.value }); }
  else if (k === 'damp') { DAMP_V.value = Math.max(0, v); if (DAMP.tex.value) DAMP.rect.value.w = DAMP_V.value; }
  else if (k === 'lamps') lampsPut(v);
  else if (k === 'rain') { rainPut(v); if (wetMirror) wetMirror.rain = DAMP.rain.value; if (worldLamps) worldLamps.rain = Math.min(1, DAMP.rain.value); }      // (Riga's streets after rain: RAIN in src/world/terrain.js)
  else if (k === 'wetk') { if (wetMirror) wetMirror.strength = Math.max(0, v); }      // (the wet stones' mirror and how long its lights are drawn out: src/wetmirror.js)
  else if (k === 'leafy') { if (lampLight) { lampLight.strength = Math.max(0, v); poolsPut(); } }      // (the street lamps' light through the trees: src/lamplight.js)
  else if (k === 'wets') { if (wetMirror) wetMirror.streak = Math.max(0, v); }
  else if (k === 'wleaf') LEAVES.value = Math.max(0, v);
  else if (k === 'rwear' || k === 'rpaint' || k === 'rwater') roadWorn?.set(k, v);      // (how worn the streets are: src/world/roadwear.js)
  else if (k === 'litwin') { LIT.value = Math.min(1.5, Math.max(0, v)); if (RIGA && ROOMS) ROOM.uRooms.value.x = 0.34 + 0.2 * LIT.value; }      // (Riga's houses: src/world/hml/houses.js)
  else if (k === 'rooms') ROOM.uRooms.value.x = Math.min(1, Math.max(0, v));      // (Helsinki's and Hämeenlinna's lit windows and how worn their walls are: src/world/rooms.js)
  else if (k === 'wear') ROOM.uRooms.value.w = Math.min(2, Math.max(0, v));
  else if (k === 'along') WALL_ALONG.value = Math.min(3, Math.max(0, v));      // (how much a wall changes from end to end: src/world/alongwall.js)
  else if (k === 'bow') { if (rainbow) rainbow.k = v; }
  else if (k === 'amber') amberPut(Math.min(1, Math.max(0, v)));
  else if (k === 'cloud') sky.material.uniforms.uCloud.value = Math.max(0, v);
  else if (k === 'srays') { if (sunRays) sunRays.amount = Math.min(3, Math.max(0, v)); }
  else if (k === 'crays') { if (sunRays) sunRays.cloudAmount = Math.min(3, Math.max(0, v)); }
  else if (k === 'mrays') { if (sunRays) sunRays.mistAmount = Math.min(3, Math.max(0, v)); }
  else if (k === 'dapple') dappleK.d = Math.min(2, Math.max(0, v));
  else if (k === 'cdapple') dappleK.car = Math.min(2, Math.max(0, v));
  else if (k === 'pfilm') PAVE_FILM.value = Math.min(4, Math.max(0, v));                             // (the tarmac's thin mirror on paving: src/world/stone3d.js)
  else if (k === 'stone') { stoneDepth.k = v; stoneAt(0); }                                         // (how far paving stones stand out of their joints: src/world/stone3d.js)
  else if (k === 'cshadow') { if (carShade) carShade.k = v; }                        // (the shade under the cars: src/cars/carshade.js)
  else if (k === 'clights') { if (carLights) carLights.k = v; }                      // (the cars' lamps in Helsinki and Hämeenlinna: src/cars/carlights.js)
  else if (k === 'clrays') { if (carLights) carLights.rays = v; }
  else if (k === 'clstone') { if (carLights) carLights.stones = v; }
  else if (k === 'clworld') { if (worldLamps) worldLamps.k = v; }                    // (what their light does past the road: src/cars/worldlamps.js)                    // (and what shows of their light in the air)
  else if (k === 'feet') FEET.value = Math.min(1.5, Math.max(0, v));                // (shade, earth and long grass where things meet the ground: src/world/feet.js)
  else if (k === 'corner') cornerK.shade = Math.min(2, Math.max(0, v));             // (the shade in corners and the light between trees: src/corner.js)
  else if (k === 'airsun') cornerK.air = Math.min(4, Math.max(0, v));
  else if (k === 'carao') CAR_AO.value.x = Math.min(2, Math.max(0, v));
  else if (k === 'carlow') carAOLow(Math.min(4, Math.max(0, v)));
  else if (k === 'carshade') CAR_AO.value.y = Math.min(2, Math.max(0, v));
  else if (k === 'cshade') dappleK.c = Math.min(2, Math.max(0, v));
  else if (k === 'fslit') { FOG_SHADE.w = Math.min(1, Math.max(0, v)); }
  else if (k === 'dust') motes.amount = v;
  else if (k === 'speck') motes.speck = v;
  else if (k === 'leaves') motes.leaves = v;
  else if (k === 'gmist') { if (groundMist) groundMist.amount = Math.min(1, v); }
  else if (k === 'gmsize') { if (groundMist) groundMist.size = v; }
  else if (k === 'gmwide') { if (groundMist) groundMist.wide = v; }
  else if (k === 'gmmid') { if (midMist) midMist.amount = Math.min(1, v); }
  else if (k === 'gmmidh') { if (midMist) midMist.lift = v; }
  else if (k === 'gmmidv') { if (midMist) midMist.spread = v; }
  else if (k === 'gmmidsz') { if (midMist) midMist.size = v; }
  else if (k === 'autumn') TREE_LOOK.uAutumn.value = Math.min(4, Math.max(0, v));     // (the broadleaves' turning and the crowns'
  else if (k === 'bare') TREE_LOOK.uBare.value = Math.min(1.5, Math.max(0, v));        // thinning, src/world/realtrees.js TREE_LOOK)
  else if (k === 'tcon') TREE_LOOK.uCon.value = Math.min(1.5, Math.max(0.3, v));       // (the trees' and bushes' own contrast
  else if (k === 'tsat') TREE_LOOK.uTSat.value = Math.min(1.5, Math.max(0, v));        // and colour, 1 as before)
  else if (k === 'tfit') TREE_LOOK.uTFit.value = Math.min(0.6, Math.max(0, v));        // (the air's veil over them, 0 none)
  else if (k === 'wfloor') WOOD.open.value = Math.min(2, Math.max(0, v));              // (the wood's floor out to the track, 0 none)
  else if (k === 'mfloor') WOOD.field.value = Math.min(2, Math.max(0, v));             // (the open field's litter near the laps, 0 none)
  else if (k === 'mvary') { if (RICH_TARTU) GREEN.vary.value = Math.min(1.5, Math.max(0, v)); }   // (Majoraadi's turf in pastel patches)
  else if (k === 'mgreen') { if (RICH_TARTU) GREEN.amt.value = Math.min(1.5, Math.max(0, v)); }   // (Majoraadi's grass greener, 0 the photo's)
  else if (k === 'mist') { MIST.value = Math.min(0.9, Math.max(0, v)); look?.set({ mist: MIST.value }); }      // (the finish lights the fog towards the sun, src/look.js)
  else look.set({ [k]: v });
}
// A whole look under a number (Martin, 14 Dec 2026, sending his sliders' line back within the hour: "lets try this as
// option2"): option 1 is the defaults as they stand, a further one a line as the sliders write it. ?opt=2 starts the
// page with it (and ?set= then changes single values of it), and the sliders' panel has a button for each, to have one
// after the other on the same view. Which of them is the default is his to say; a new option is a line here.
const LOOK_OPTS = {
  // (his second line for it, the same day at 16:37, with the mirror, shafts, lens, clouds and dust on the panel by then:
  // "save these settings now under option 2 and make 2 default that appears")
  // (and his third, 17:12, with the fog, the dust's size and the leaves: "new defaults")
  // (his line of 14 Dec 23:35 Tallinn: "also new defaults")
  // (his line of 15 Dec 10:02: "new defaults", the haze in to 270 m with the far trees kept to 450)
  // (his line of 16 Dec 10:31: "new rapla defaults", with the lens blur, the haze in to 200 m and far trees to 340)
  // (his line of 16 Dec 22:49 Tallinn: "add new defaults to rapla", the lens blur halved, patchy fog off, the road's mirror up)
  // (his line of 17 Dec 13:50 Tallinn: "new rapla defaults", the road's thin mirror 0.8, low clouds at 60 m)
  // (his line of 17 Dec 15:33 Tallinn: "also new rapla defaults", low clouds at 15 m, the low mist's middle layer)
  // (his line of 17 Dec 17:19 Tallinn: "new rapla defaults", low clouds 3, road film 1, road kept sharper 3.5)
  // (his line of 19 Dec 15:28 Tallinn: "new rapla defaults", this line exactly)
  // (20 Dec 2026, 21:04 Tallinn, his "also move to zero in pärnu and rapla: glow, glow width, lens streak": glow, spread, lens 0)
  // (20 Dec 2026, 21:09 Tallinn, his "drop fog shadows every where, set to 0. in compensation bump up fog darkness by 0.1 in all cities")
  2: 'curve:0.56,sat:0.9,green:0.3,vig:1.4,grain:0.012,dusk:0.5,glow:0,knee:0.9,spread:0,blur:0.9,dof:0.35,lenstype:0,btone:0.45,bgrain:1,bgsize:1,droad:3.5,dahead:0.6,dside:0.5,lens:0,sunh:23,amber:0.5,cloud:1,shaft:3.8,srays:2.55,crays:1.05,mrays:3,dapple:1,cdapple:0.85,haze0:0,haze1:200,haze2:380,ftone:0.8,bhaze:0.9,bcool:0.12,mist:0.04,fdark:0.35,fsat:1.1,fgrain:0.05,fshadow:0,fslit:0.2,lowc:3,lowh:15,lowt:0.75,lowsat:1.15,cshade:1,gmist:0.25,gmsize:2.05,gmwide:4,gmmid:0.15,gmmidh:5,gmmidv:1.15,gmmidsz:3,mdark:0.3,msat:1.25,mirror:2.5,rroad:1.5,sroad:2.8,froad:3.2,topsky:1.5,gloss:0.2,streak:1.2,lgloss:0.85,film:1,line:0.1,rough:1,patch:0.85,damp:0.5,puddle:1.5,pudamt:1,dew:1.4,dewamt:0.65,gravel:0.65,gpatch:0.35,tcon:1,tsat:1,tfit:0.02,autumn:1.45,bare:1.3,wfloor:1,mfloor:1.05,dust:1.3,speck:0.1,leaves:1',
};
// (30 Dec 2026, Martin: "reduce speed blur in all cities except rapla by 0.15": Pärnu's `blur` 0.5 to 0.35, the others' and Biķernieki's own 0.8 to 0.65)
// (the Audru circuit's trial, ?rich=1 in Pärnu: Martin's line of 15 Dec 2026 10:02 Tallinn, "new defaults. also do the
// implementation now in audru too", with two values of its own for open fields and a start that faces the sun: the haze
// thick by 500 m and the far things kept thinly to 1.3 km (his 270 and 450 hid the lap's far side, 750 m from the
// line, and the map loads no further than the haze's end); his shafts 3.8 since the lens shuts down for an open sun)
// (20 Dec 2026, 12:34 Tallinn, his "pärnu only defaults:" with this line, exactly: the haze thick by 420 m, far things to 490)
  // (20 Dec 2026, 21:09 Tallinn, his "drop fog shadows every where, set to 0. in compensation bump up fog darkness by 0.1 in all cities")
// (2 Jan 2027, Martin: "change pärnu low mist to 0.1", 0.05 before)
if (PARNU) LOOK_OPTS[2] = 'curve:0.46,sat:0.99,green:0.22,vig:1.26,grain:0.012,dusk:0,glow:0,knee:0.87,spread:0,blur:0.35,dof:0.2,lenstype:0,btone:0.35,bgrain:0.5,bgsize:1,droad:4.8,dahead:1,dside:0.75,lens:0,sunh:21,amber:0.15,cloud:1.2,shaft:3.8,srays:2,crays:2.25,mrays:3,dapple:1,cdapple:0.75,haze0:0,haze1:420,haze2:490,ftone:0.95,bhaze:0.9,bcool:0.12,mist:0.04,fdark:0.3,fsat:1,fgrain:0.05,fshadow:0,fslit:0.3,lowc:3,lowh:13,lowt:0,lowsat:1,cshade:2,gmist:0.1,gmsize:1.4,gmwide:4,gmmid:0.15,gmmidh:20,gmmidv:0.75,gmmidsz:3,mdark:0.2,msat:1,mirror:2.8,rroad:2.2,sroad:3.2,froad:3.6,topsky:1.6,gloss:0,streak:1.2,lgloss:1,film:0.45,line:0.2,rough:1,patch:0.65,damp:0.1,puddle:0.75,pudamt:0.4,dew:0.4,dewamt:0.7,gravel:0.2,gpatch:0.35,tcon:1,tsat:0.6,tfit:0.06,autumn:1.3,bare:0.95,wfloor:1,mfloor:1.2,dust:3.1,speck:0.1,leaves:1';
// (Tartu's trial, ?rich=1 on a Tartu page: Rapla's line with the haze of a town, thick by 600 m and the far things kept
// thinly to 900, for him to tune with ?tune=1; of its values those of the parts a Tartu page has not are left out)
// (and Tallinn's, the same line: Martin, 15 Dec 2026 late, "add everything in the same way to tallinn too, with same
// parameters")
// (Hämeenlinna takes Tartu's line too: Martin, 20 Dec 2026, of the first pictures of Ahvenisto, "use tartu slider defaults here")
if (RICH_TOWN || HML || BORN_NEW) {
  // Tartu's one look (he, 15 Dec 2026 20:38 Tallinn: "i would like one city to stick to one look", and having tried the
  // golden evening, clear day, overcast and autumn ones, at 23:56: "tartu defaults." with his own line): the haze thick
  // by 240 m and far things kept to 330, so the map loads to 410 m. No damp in it (he: "dampness actually is out of the
  // question"); the road's thin mirror, its racing line, its texture and its broad patches (film, line, rough, patch) his
  // too since 23:49 Tallinn ("new tartu defaults (modififed the tarmac mirror etc", and "make sure that this approach is
  // used in tallinn aswell").
  // (his line of 16 Dec 2026, 14:27 Tallinn: "add new tartu defaults")
  // (and since 18:39 Tallinn the same day Tallinn's new line, below, for Tartu too: "add those defaults to tartu too")
  // (17 Dec 2026, 15:02 Tallinn, his "new default. for tartu and tallinn:" with this line)
  // (17 Dec 2026, 17:11 Tallinn, his "new to tartu and tallinn": this line)
  // (17 Dec 2026, 19:07 Tallinn, his "new defaults for tartu and tallin": this line; mgreen/mvary kept as they were)
  // (17 Dec 2026, 19:43 Tallinn, his "new defaults fro tallinn and tartu": this line; mgreen/mvary kept as they were)
  // (17 Dec 2026, 21:08 Tallinn, his "ok make these defauo tin tartu antd tallinn": this line, exactly)
  // (17 Dec 2026, 23:08 Tallinn, his "again new trt tln defaults": this line, exactly)
  // (18 Dec 2026, 13:42 Tallinn, his "new tartu and tln defaults": this line, exactly)
  // (18 Dec 2026, 14:06 Tallinn, his "new trt tln defaults": this line, exactly)
  // (18 Dec 2026, 14:37 Tallinn, his "fog darkness to 0.50 in tln and tartu")
  // (18 Dec 2026, 15:14 Tallinn, his "new trt tln defaults": this line, exactly)
  // (19 Dec 2026, 16:13 Tallinn, his line of 16:11 for phones too: "you can do changes for phones too. just leave the car
  // mirror updates differing": the computers' line with the car's mirror as before, cdapple 1, rroad 1.8, topsky 1.8)
  // (20 Dec 2026, 21:02 Tallinn, his "turned down a few things ... make default in tartu and tln": glow, spread, mist, gmist 0, lens 0; fog darkness back to 0.5 at 21:06, "accidentaly moved fog darnkess to 0")
  // (20 Dec 2026, 21:09 Tallinn, his "drop fog shadows every where, set to 0. in compensation bump up fog darkness by 0.1 in all cities")
  LOOK_OPTS[2] = 'curve:0.44,sat:0.9,green:0.1,vig:1.2,grain:0.012,dusk:0,glow:0,knee:0.95,spread:0,blur:0.65,dof:0.25,lenstype:0,btone:0.5,bgrain:1.5,bgsize:1,droad:6,dahead:0.6,dside:0.5,lens:0,sunh:21,amber:0.3,cloud:1,shaft:4.6,srays:2.75,crays:0.95,mrays:3,dapple:0.25,cdapple:1,carao:0.7,carlow:2,carshade:0.35,haze0:0,haze1:300,haze2:400,ftone:0.95,bhaze:1.1,bcool:0.12,mist:0,fdark:0.6,fsat:1,fgrain:0,fshadow:0,fslit:0.4,lowc:2.55,lowh:71,lowt:0,lowsat:0.8,cshade:1,gmist:0,gmsize:1.25,gmwide:2.3,gmmid:0.2,gmmidh:20,gmmidv:1.2,gmmidsz:3,mdark:0.15,msat:1.25,mirror:2.5,rroad:1.8,sroad:2.8,froad:3.2,topsky:1.8,gloss:0.2,streak:2.5,lgloss:1.5,film:0.75,line:0,rough:1,patch:0.85,gpatch:1,glass:1,glasso:0.1,tcon:0.5,tsat:0.5,tfit:0.12,autumn:1.1,bare:1.4,wfloor:1,mfloor:1,mgreen:0.6,mvary:0.95';
  // Tallinn's own since 16 Dec 2026 (Martin, 13:35 Tallinn: "could you save this for tallinn:" with his line); Tartu keeps
  // the line above
  // (his second, 18:36 Tallinn the same day: "save tallinn new defaults")
  // (17 Dec 2026, 10:46 Tallinn, his "new tln and tartu defaults": the same line for both)
  // (17 Dec 2026, 15:02 Tallinn, his "new default. for tartu and tallinn:": the same line for both)
  // (17 Dec 2026, 17:11 Tallinn, his "new to tartu and tallinn": the same line for both)
  // (17 Dec 2026, 19:07 Tallinn, his "new defaults for tartu and tallin": this line; mgreen/mvary kept as they were)
  // (17 Dec 2026, 19:43 Tallinn, his "new defaults fro tallinn and tartu": this line; mgreen/mvary kept as they were)
  // (17 Dec 2026, 21:08 Tallinn, his "ok make these defauo tin tartu antd tallinn": this line, exactly)
  // (17 Dec 2026, 23:08 Tallinn, his "again new trt tln defaults": this line, exactly)
  // (18 Dec 2026, 13:42 Tallinn, his "new tartu and tln defaults": this line, exactly)
  // (18 Dec 2026, 14:06 Tallinn, his "new trt tln defaults": this line, exactly)
  // (18 Dec 2026, 14:37 Tallinn, his "fog darkness to 0.50 in tln and tartu")
  // (18 Dec 2026, 15:14 Tallinn, his "new trt tln defaults": this line, exactly)
  // (19 Dec 2026, 16:13 Tallinn, his line of 16:11 for phones too: "you can do changes for phones too. just leave the car
  // mirror updates differing": the computers' line with the car's mirror as before, cdapple 1, rroad 1.8, topsky 1.8)
  // (20 Dec 2026, 21:02 Tallinn, his "turned down a few things ... make default in tartu and tln": glow, spread, mist, gmist 0, lens 0; fog darkness back to 0.5 at 21:06, "accidentaly moved fog darnkess to 0")
  // (20 Dec 2026, 21:09 Tallinn, his "drop fog shadows every where, set to 0. in compensation bump up fog darkness by 0.1 in all cities")
  if (RICH_TALLINN) LOOK_OPTS[2] = 'curve:0.44,sat:0.9,green:0.1,vig:1.2,grain:0.012,dusk:0,glow:0,knee:0.95,spread:0,blur:0.65,dof:0.25,lenstype:0,btone:0.5,bgrain:1.5,bgsize:1,droad:6,dahead:0.6,dside:0.5,lens:0,sunh:21,amber:0.3,cloud:1,shaft:4.6,srays:2.75,crays:0.95,mrays:3,dapple:0.25,cdapple:1,carao:0.7,carlow:2,carshade:0.35,haze0:0,haze1:300,haze2:400,ftone:0.95,bhaze:1.1,bcool:0.12,mist:0,fdark:0.6,fsat:1,fgrain:0,fshadow:0,fslit:0.4,lowc:2.55,lowh:71,lowt:0,lowsat:0.8,cshade:1,gmist:0,gmsize:1.25,gmwide:2.3,gmmid:0.2,gmmidh:20,gmmidv:1.2,gmmidsz:3,mdark:0.15,msat:1.25,mirror:2.5,rroad:1.8,sroad:2.8,froad:3.2,topsky:1.8,gloss:0.2,streak:2.5,lgloss:1.5,film:0.75,line:0,rough:1,patch:0.85,gpatch:1,glass:1,glasso:0.1,tcon:0.5,tsat:0.5,tfit:0.12,autumn:1.1,bare:1.4,wfloor:1,mfloor:1,mgreen:0.6,mvary:0.95';
  // A computer's own line in both towns, a phone keeps the one above (Martin, 19 Dec 2026, 09:43 Tallinn: "slight tweaks to
  // trt ant tln mirror parameters. is it possible to leave mobile as is but to add these to desktop only for the two
  // cities?": this line, exactly: CAR SUN DAPPLE 0.85, REAR ROAD and TOP SKY MIRROR 1.5, the road's film 0.75, where a phone keeps 1, 1.8, 1.8 and 0.8)
  // (19 Dec 2026, 16:11 Tallinn, his "small tweaks to trt and tln": this line, exactly, the lens blur's dof 0.25, btone 0.5,
  // dahead 0.6 and dside 0.5 new in it; a computer's, as the morning's)
  // (20 Dec 2026, 21:02 Tallinn, his "turned down a few things ... make default in tartu and tln": glow, spread, mist, gmist 0, lens 0; fog darkness back to 0.5 at 21:06, "accidentaly moved fog darnkess to 0")
  // (20 Dec 2026, 21:09 Tallinn, his "drop fog shadows every where, set to 0. in compensation bump up fog darkness by 0.1 in all cities")
  if (!isTouch) LOOK_OPTS[2] = 'curve:0.44,sat:0.9,green:0.1,vig:1.2,grain:0.012,dusk:0,glow:0,knee:0.95,spread:0,blur:0.65,dof:0.25,lenstype:0,btone:0.5,bgrain:1.5,bgsize:1,droad:6,dahead:0.6,dside:0.5,lens:0,sunh:21,amber:0.3,cloud:1,shaft:4.6,srays:2.75,crays:0.95,mrays:3,dapple:0.25,cdapple:0.85,carao:0.7,carlow:2,carshade:0.35,haze0:0,haze1:300,haze2:400,ftone:0.95,bhaze:1.1,bcool:0.12,mist:0,fdark:0.6,fsat:1,fgrain:0,fshadow:0,fslit:0.4,lowc:2.55,lowh:71,lowt:0,lowsat:0.8,cshade:1,gmist:0,gmsize:1.25,gmwide:2.3,gmmid:0.2,gmmidh:20,gmmidv:1.2,gmmidsz:3,mdark:0.15,msat:1.25,mirror:2.5,rroad:1.5,sroad:2.8,froad:3.2,topsky:1.5,gloss:0.2,streak:2.5,lgloss:1.5,film:0.75,line:0,rough:1,patch:0.85,gpatch:1,glass:1,glasso:0.1,tcon:0.5,tsat:0.5,tfit:0.12,autumn:1.1,bare:1.4,wfloor:1,mfloor:1,mgreen:0.6,mvary:0.95';
}
// (the Toomemägi lap's worn line half as shiny to the eye, 0.45 for 1.5 (0.75 hardly showed: the finish holds the brightest back), going over into the road along with the wear, tools/race/toome-gloss.py: 30 Dec 2026, Martin:
// "toomemägi ideal line. perhaps make it also a bit less shiny, by 50% with smooth transition")
if (RICH_TARTU) LOOK_OPTS[2] += ',lgloss:0.45';
// Rapla's car mirror as the towns have it (Martin, 19 Dec 2026, 11:14 Tallinn: "Can you add the car mirror settings from Trt
// tln to Rapla too. Only car mirror parts"): the paint's mirror and its road, side, front and top gains and the car's sun
// dapple from the towns' lines, a computer's from theirs and a phone's from theirs; the rest of Rapla's line as it was
if (RAPLA) LOOK_OPTS[2] += isTouch ? ',mirror:2.5,rroad:1.8,sroad:2.8,froad:3.2,topsky:1.8,cdapple:1' : ',mirror:2.5,rroad:1.5,sroad:2.8,froad:3.2,topsky:1.5,cdapple:0.85';
// (the sun through the crowns in bright patches on the ground: Martin, 24 Dec 2026, "to get nice shadows as it lets more
// sun gom through"; the towns' 0.25 was picked over the old trees' flat sheets, whose spots of sun were the picture's own)
if (NEW_RAYS || (NEW_TREES && !isTouch)) LOOK_OPTS[2] += ',dapple:1.3';
// Riga's own (Martin, 24 Dec 2026: "a bit of an artsy vaporwave look ... some hazyenss, fogginess, but not too drastic. Not too dark. Still keep realism"): the towns' line, its fog lighter and
// further off, a thin mist by the ground, the corners of the picture less dark, the colours fresher. (The haze from 220 m on and darker, 0 and 0.2 before: he, 30 Dec
// 2026, of the far wood at Biķernieki, "not that naturally lighted", then "over all Latvia": it lay over most of that wood, paler than the night sky behind it)
if (RIGA) LOOK_OPTS[2] += ',sat:0.98,vig:0.4,curve:0.3,fdark:0.55,haze1:360,haze2:460,haze0:220,gmist:0.12,amber:0.2,tcon:0.6,tsat:0.62,autumn:0.7,leafy:0.35';      // (leafy: a street lamp adds little to a bright evening; whole, it drowned the joints between the stones)
// Finland's cities: Ahvenisto's own, Helsinki's too since 25 Dec 2026 (Martin: "Let's try adding ahvenisto northern lights look over all Finland, so Helsinki
// too"); the sky they open with is AURORA (`SKY_FIRST` in src/cities/<city>.js)
if (HML || HEL) {
  // (and the finish as film (Martin, 21 Dec 2026, of Ahvenisto: "think of next 10 ideas to increase realistic film quality
  // look. Implement all"): the grain shaped as film's, a little stronger, and a lens's colour fringe at the frame's edges;
  // Tartu's own values as they are, these two new to the line)
  // (22 Dec 2026, Martin: "in ahvenisto enable tarmac mirror thin. and then all the stoens adn patches mods ontop of it": the
  // towns' TARMAC MIRROR (THIN) 0.75, broken by MIRROR TEXTURE (STONES) 1 and MIRROR PATCHINESS (BROAD) 0.85 as there, and the DRY
  // ROAD CAP that held it to a tenth off. The film grain's shape has a name of its own since, `filmg`: as `film` it had moved
  // the tarmac's mirror instead, whose name that was)
  LOOK_OPTS[2] += ',film:0.75,rough:1,patch:0.85,drycap:0,filmg:1,fringe:0.5,grain:0.016,halo:0.6,print:0.6,autumn:2.5,tsat:0.7';
  // (its clouds as his own sliders had them, 24 Dec 2026, "use cloud settings from here for ahvenisto": the thin high ones whole and no heaps;
  // which great clouds stand there is its sky's, AURORA in src/sky/styles.js)
  if (NEW_SKY) LOOK_OPTS[2] += ',ccum:0,calto:1,ccir:1';
  // (and the shade in nooks and corners stronger, 26 Dec 2026, "do all 1-9 but reduce the dirtyness effect by a bit": src/corner.js, `deep`)
  if (NORTH) LOOK_OPTS[2] += ',corner:1.15';
  // (Helsinki Thunder's worn line: the road's thin mirror a third as strong there, the glow and the moon's streak on its stones two thirds: 30 Dec 2026, Martin:
  // "a bit less of mirroring on the ideal line with a smooth transition")
  if (HEL) LOOK_OPTS[2] += ',line:0.35,lgloss:0.65';
}
// Estonia's cities: what came later and is not live yet (EE_MORE, src/city.js)
if (EE_MORE) LOOK_OPTS[2] += parts[CITY].LOOK_MORE;
// Hämeenlinna's grade to compare (ChatGPT's plan of 21 Dec 2026, #2274, Martin "let's do them all yes"): option 3 its
// softer, cooler colour with a lower sun (the road's mirror kept as the dry cap leaves it: Martin, the same evening, "I
// really do like the mirror even in dry conditions"), option 4 the same with a wider haze (the map loads further with it).
// ?opt=3 / ?opt=4; option 2 stays what a page opens with (their buttons on ?tune=1 went on 25 Dec 2026).
if (HML) {
  LOOK_OPTS[3] = LOOK_OPTS[2] + ',curve:0.48,sat:0.84,green:0.06,vig:0.85,grain:0.006,dof:0.12,sunh:17,amber:0.24,dapple:0.42,carao:0.85,glow:0,mist:0,gmist:0';
  LOOK_OPTS[4] = LOOK_OPTS[3] + ',haze1:340,haze2:440';
}
// the option a Rapla page opens with (?opt=1 the values as the code has them, the look before his line)
const LOOK_START = 2;
const lookPairs = (line) => (line || '').split(',').map((kv) => kv.split(':')).filter(([k, v]) => k && v && Number.isFinite(+v) && typeof lookGet(k) === 'number').map(([k, v]) => [k, +v]);
// (twice: the haze's two ends hold each other 20 m apart, whichever of them is put first)
// (the sky first: a theme's own values, src/sky/themes.js, are the ones a line's come over)
function lookSet(pairs) { for (const [k, v] of pairs) if (k === 'sky') lookPut(k, v); for (let i = 0; i < 2; i++) for (const [k, v] of pairs) lookPut(k, v); }
// (option 1: what this page began with, of every value an option names)
const lookOpts = { 1: [...new Set(Object.values(LOOK_OPTS).flatMap((line) => lookPairs(line).map(([k]) => k)))].map((k) => [k, lookGet(k)]) };
for (const n of Object.keys(LOOK_OPTS)) lookOpts[n] = lookPairs(LOOK_OPTS[n]);
function lookOpt(n) { const o = Object.keys(lookOpts).includes(String(n)) ? lookOpts[n] : null; if (o) lookSet(o); return !!o; }
if (params.get('opt')) lookOpt(params.get('opt')); else if (LIGHT_LOOK) lookOpt(LOOK_START);
newSky?.dress(lookGet, lookPut);
// (a place in the city with a look of its own, worn by where the view is: Biķernieki's, src/world/riga/biklook.js; ?placelook=0 without. A value from the address or a slider goes before it)
let tuneUi = null;
const placeLook = newSky && HAZE && parts[CITY].createBikLook && !params.get('opt') && params.get('placelook') !== '0' ? parts[CITY].createBikLook({ get: lookGet, put: lookPut, styles: newSky.styleNow, phone: isTouch, told: () => tuneUi?.show() }) : null;
if (placeLook) newSky.styleNow.leaving = placeLook.off;
{ const own = lookPairs(params.get('set')); lookSet(own); if (placeLook) for (const [k] of own) placeLook.free(k); }
if (params.get('tune') === '1' && (look || HAZE)) import('./tune.js').then((m) => { tuneUi = m.createTune({ get: lookGet, put: placeLook ? (k, v) => { placeLook.free(k); lookPut(k, v); } : lookPut, base: placeLook?.base, again: placeLook?.again, phone: isTouch, skies: newSky && !SKY_KEPT ? { names: newSky.names, list: parts[CITY].skyList(parts[CITY].SKY_THEMES), label: parts[CITY].SKY_THEMES ? `${CITY} THEME`.toUpperCase() : 'SKY', keep: (i) => parts[CITY].skyKeep(i, parts[CITY].SKY_FIRST) } : null }); });
// (RICH · ON / OFF: the same spot reloaded with the richer look turned over, on a page whose address names rich; src/richflip.js)
createRichFlip({ pose: () => (mode === 'drive' ? { x: car.x, z: car.z, yaw: car.yaw } : null), line: () => tuneUi?.text(), shown: () => mode === 'drive' && !driveBarUp && !bigmap?.isOpen });
// how far round the car the map is loaded: the graphics level's distance, and nothing past the place's haze (80 m more
// than its end: a square is loaded when its nearest corner is that near, and its things stand up out of it)
const loadR = () => Math.min(quality.loadRadius, hazeEnd + 80, EARLY > 1 ? 250 : Infinity);
// and how far off a square may lie before it goes: 500 m more, for whoever turns round or drives a lap. A car in the air does neither: on
// a phone short of memory what it flies away from goes 150 m past the loaded circle (Martin, 24 Dec 2026, an iPhone 13 gone in the air
// or on landing from an ERM jump: half of all shapes it held on a flight over the city stood more than 500 m behind). `?flykeep=500`
const FLY_KEEP = tightPhone ? +(params.get('flykeep') || 150) : 500;
const keepR = () => loadR() + (flying(car) ? FLY_KEEP : 500);
// (calm: nobody is watching the road, in the garage or under GETTING READY; phones take the rung with shadows there)
const gfx = createQuality({ renderer, canvasDpr, sun: lights.sun, scene, camera, quality, setTrees: setTreeDistance, setFar, firstUse: (o) => warmer.firstUse(o, true), shadows: (r) => warmer.shadows(r), calm: () => mode !== 'drive' || readyOn > 0 }, gfxCaps, {
  locked: lockedLow, software: gpu.software, phone: isTouch, clue: IOS ? deathClue : null, gone: IOS ? gfxLoss.gone : null, givesWay: IOS,
  headless: navigator.webdriver && params.get('gfx') !== 'auto',   // automated test runs keep the full settings, so their pictures stay comparable
  // (a computer's first visit starts where a graphics chip like its own can hold 60 a second: src/chips.js)
  first: CHIP ? (levels) => firstRung(CHIP, levels, innerWidth * innerHeight / 1e6) : null, plain: !!PLAIN_WHY, careful: !!CHIP,
});
// The cars' lamps, once every car and the camera stand where this frame has them (src/cars/carlights.js): ours while it is drawn, and the others
const remoteOf = (id) => mp?.remote(id);
function carLightsFrame(dt) {
  const own = model && model.group.visible && mode !== 'loading' && !(dragRp && watch?.id === '~replay');
  carLights.update(dt, own ? car : null, own ? model : null, mp?.bodies() || NO_CARS, remoteOf, camera, look?.rows || renderer.domElement.height);
  if (worldLamps) worldLamps.update(dt, own ? model.group : null, car, own ? carLights.lampsOf(car.spec, car.halfWid, car.halfLen) : null, world);
}
// Riga's air and light, and what drifts and steams under the northern lights, once a frame (src/world/riga/ambience.js, src/north/air.js)
const AMB_OWN = { car: null, group: null, brake: false };
function ambienceFrame(dt) {
  const own = model && mode !== 'loading' && !intro && !watch?.active ? AMB_OWN : null;
  if (own) { own.car = car; own.group = model.group; own.brake = car.brake > 0 && mode === 'drive'; }
  ambience.update(elapsed, dt, camera, world, own, scene.fog.near, Math.floor(scene.fog.far), north ? north.glow.breath : LAMPS.value);
}
// Effects follow the graphics level too: once auto has had to go below full sharpness the tyre and
// soot smoke is thinned out, and on the bottom rungs the engine sound loses its echoes and reverb,
// only the nearest other car is heard and other cars smoke only close by.
let mistDetail = 1, mistHeld = false, fogFour = false, fogHeld = false;      // (fxHoldPut, below)
// (how far from the eye the ground is drawn whole, and that way drawn in as the car goes faster: the road streams past there. Riga's stays: its wet stones shine far off)
const FINE_TO = +(params.get('finefar') || (RIGA ? 1e5 : 30));
let fineTo = 1e5;
function fineStep() { FINE.value = fineTo > 0 && fineTo < 1e4 ? Math.max(1, fineTo * Math.min(1, (110 - speedCut.kmh) / 40)) : fineTo; }
// (what is not seen at speed: the lens blur, gone from 70 to 110 km/h, and four in ten of the looks along the sun's rays; `?fastlook=0`)
const FAST_LOOK = params.get('fastlook') !== '0';
function fastPut() {
  const f = FAST_LOOK ? Math.min(1, Math.max(0, (speedCut.kmh - 70) / 40)) : 0;
  if (look) look.blurAt = (1 - f) * (1 - (drone?.mix || 0));      // (nor from the drone, whose car may be anywhere: src/drone.js)
  if (RAYS_ANEW) sunRays.fast = f;
}
function applyFx() {
  const l = gfx.levels[gfx.level];
  if (!l) return;
  // (each rung says how much of the effects it keeps, `fx` in src/quality.js: on a computer's rungs of less sharpness,
  // 92 and 85 %, all of them, as at full sharpness)
  const k = l.fx;
  smoke?.setDetail(k);
  // (the finish's glow, five small passes: gone on the rungs under 0.9 of full sharpness; its grade stays, one pass)
  if (look) look.glow = k >= 0.6;
  if (wetMirror) wetMirror.on = k >= 0.6 && !isTouch;      // (the wet streets' own mirror: a computer's with the effects)
  if (lampLight) { lampLight.on = k >= 0.6; poolsPut(); }
  lowLightOn(k < 0.6 || !temporal, !(lampLight?.on && lampLight.strength > 0));      // (what stands in their place without those passes: src/world/lowlight.js)
  if (ambience) ambience.detail(k);
  roadWear?.detail(k);
  worldLamps?.detail(k);
  if (carLights) carLights.detail(k);      // (the light of the cars' lamps on the road: our own car's alone on the bottom rungs)
  cornerOn = k >= 0.6;      // (the corner shade and the light between trees: src/corner.js)
  // (the dust and leaves at Rapla: all of them at full sharpness, half under it, none on the bottom rungs)
  if (motes) motes.detail = k === 1 ? 1 : k >= 0.6 ? 0.5 : 0;
  if (RAYS_ANEW) sunRays.detail = k;      // (how far and how finely the rays are looked for)
  mistDetail = k === 1 ? 1 : k >= 0.6 ? 0.6 : 0.3;      // (the low mist: fewer patches on lower rungs, and the hold's step, HOLD)
  if (plunges) plunges.detail = k === 1 ? 1 : k >= 0.6 ? 0.6 : 0.3;
  if (alive) alive.detail(k);      // (Helsinki's and Hämeenlinna's lit windows: their light on the ground in one drawing on the bottom rungs)
  if (parked) parked.detail = k;      // (whole parked cars: fewer and nearer on the lower rungs)
  fineTo = params.get('lightground') === '0' ? 1e5 : k >= 0.6 || (isTouch && RIGA) ? FINE_TO : 0;      // (the ground's second and third reads: none on the bottom rungs, a phone's too since 28 Dec 2026, 5 to 14 % of its frame there; Riga's as it was: src/world/terrain.js)
  stoneDepth.on = k >= 0.6;      // (paving stones stand up out of their joints: with the effects alone)
  GRASS_FX.value = k === 1 ? 1 : k >= 0.6 ? (isTouch ? 0.9 : 0.8) : isTouch ? 0.7 : 0.55;      // (the tracks' tall grass: fewer, wider tufts on the lower rungs, src/world/rpl/grassfx.js; a phone's, thinner from the start, keep more)
  PIECE_FX.value = k === 1 ? 1 : k >= 0.6 ? 0.7 : 0.45; floorFx();      // (the woods' small plants and the tracks' wrapped tyres drawn fine: fewer on the lower rungs)
  WHOLE_FX.set(k < 0.6 && !isTouch);      // (a computer's bottom rungs: fewer, bigger pieces)
  lowFx = LOW_ON && k >= 0.6 && !isTouch;      // (the low clouds before the surfaces: a computer's with the effects; a phone has the sky's)
  if (cloudPass) cloudPass.detail = k;      // (the 3D clouds' steps: src/cloudvol.js)
  LOW_AT.z = skyClouds ? 2 : lowFx ? 1 : 0;
  if (skyClouds) skyClouds.detail = k === 1 ? 1 : k >= 0.6 ? 0.7 : 0.45;      // (the sky clouds: fewer sheets on lower rungs)
  fogShadeOn = k >= 0.6 && l.shadow > 0 && !isTouch; fogShadePut();      // (the trees' shadows in the fog: a computer's, with the sun's shadow)
  fogFour = k < 1; fxHoldPut();      // (under full effects four shells, not eight: ?fogshells=8 eight; and the hold's steps)
  // (the car's reflections of the place, a small look round it a frame: on the rungs with the full shadow, which a
  // device has shown it has the room for (a phone's top is the shadow of 1024); ?reflect=1 on any rung at full sharpness)
  // (a computer's mirror is kept on the rung with the lighter shadow too, at half its rounds, and on the rung without the
  // sun's shadow at a quarter, one round a second with the fade between rounds: Martin, 15 Dec 2026, "would be cool if
  // some mirroring at least the car and tarmac is possible to keep at lower levels with lower quality". Those rungs
  // come after the frame has given up its sharpness, 92 and 85 %: `fx` 1 is every rung at the effects' full measure.)
  fxReflect = k === 1 && !STILL_MIRROR && (l.shadow >= (isTouch ? 1024 : MIRROR_FADE ? 0 : 2048) || params.get('reflect') === '1');
  mirrorLite = isTouch || l.shadow >= 2048 ? 1 : l.shadow > 0 ? 0.5 : 0.25;
  // (the clear coat lifted on a rung without the sun's shadow, where the car stands in full sun everywhere: CAR_LIFT in src/reflect.js)
  CAR_LIFT.value = l.shadow > 0 || params.get('carlift') === '0' ? 1 : +(params.get('carlift') || 1.7);
  mirrorRate();
  audio.setLite(k < 0.5);
  terrain?.setCoarse(coarseStep());
}
// The hold's effect steps (HOLD, Martin 20 Dec 2026: cheaper ways of the heaviest effects before the frame's sharpness;
// no slider's value changes): the fog's shadows from four shells, not eight, and the low and medium mist with seven
// tenths of their patches. The rung's own measure stays (applyFx), the hold only takes more off it.
function fxHoldPut() {
  FOG_PATCH.x = (fogFour || fogHeld) && params.get('fogshells') !== '8' ? 1 : 0;
  const m = mistDetail * (mistHeld ? 0.7 : 1);
  if (groundMist) groundMist.detail = m;
  if (midMist) midMist.detail = groundMist ? m : (mistHeld ? 0.7 : 1);
}
// the far ground's grid: every second line only below full sharpness (see setCoarse in terrain.js)
function coarseStep() { const l = gfx.levels[gfx.level]; return l && l.fx < 1 ? 2 : 1; }
gfx.onChange(applyFx);
gfx.onChange(() => hold.reset());      // (a new level is a new load: the hold judges afresh)
gfx.onChange(() => { dynres?.reset(); spotSharp?.forget(); });
// Weak desktops get the phones' lighter setup as well: pictures kept small and held once, a still picture
// behind the opening menu and fewer, simpler parked cars. A desktop counts as weak when the browser says
// so before anything is drawn (weakDesktop in quality.js), when graphics are set to LOW, or when auto
// graphics settled below full sharpness the last time. One that turns out slow while driving gets the
// small pictures then (see liteLate in the frame loop); the rest from its next visit. ?lite tries it
// on any computer, ?lite=0 turns it off. (Test runs draw without a graphics card: they stay full.)
const lowRung = () => { const l = gfx.levels[gfx.level]; return !!l && l.fx < 1; };
let liteWhy = isTouch || params.get('lite') === '0' ? '' : params.has('lite') ? 'asked for with ?lite'
  : highSaid || navigator.webdriver ? '' : weakDesktop(chipGpu) || (lowRung() ? (gfx.fresh ? 'a small graphics chip' : gfx.mode === 'auto' ? 'slow last time' : 'graphics set low') : '');
const lite = isTouch || !!liteWhy;
// What a small graphics chip reads less of, for the visit (src/chips.js says which kind it is).
function forSmallChip() {
  if (CHIP) console.info(`Graphics chip of the ${CHIP} kind: ${gpu.renderer}${gfx.fresh ? `, first visit starts at level ${gfx.level + 1} of ${gfx.levels.length}` : ''}`);
  const high = gfx.mode === 'high', ground = params.get('lightground');
  // the ground's program in its light form: for a small chip, or a computer that starts it light; HIGH picked by hand has all of it
  lightGround(ground === '1' || (ground !== '0' && !isTouch && !high && (CHIP === 'old' || CHIP === 'office' || !!liteWhy || !!xlow)));
  // and its pictures read along a slant fewer times: 2 at most on an old chip, 4 on an office one, of the 8 the ground and the house fronts ask for. Weighed on the
  // software card, 24 Dec 2026: 4 to 7 % of a frame on the lowest level, 1 to 3 % on MEDIUM, and side by side not told from 8. ?aniso=N another most, 16 as they ask
  const ANISO = +params.get('aniso') || (isTouch || high ? 16 : CHIP === 'old' ? 2 : CHIP === 'office' ? 4 : 16);
  if (ANISO < 16) { const caps = renderer.capabilities, most = caps.getMaxAnisotropy(); caps.getMaxAnisotropy = () => Math.min(ANISO, most); }
}
forSmallChip();
// light mode paints the hand-built house fronts, shop signs and walls with fewer pixels per metre
// (0.6 each way: a third of the memory). ?paint=1 keeps them full; ?paint=0.5 tries another scale.
// The extra low setup paints them at 0.45: its picture is drawn at half sharpness, where the difference is
// not seen, and painting a house front and sending it to the graphics card were among the longest single
// steps on an old computer (0.1 s and more each, Martin's 2019 MacBook Air, 21 Nov 2026).
if (params.has('paint')) setPaintScale(+params.get('paint') || 1);
else if (EARLY) setPaintScale(Math.min(screen.width, screen.height) < 700 ? 0.3 : 0.4);
else if (xlow || (tightPhone && Math.min(screen.width, screen.height) < 700)) setPaintScale(0.45);   // (a tight phone, not a tablet's big screen: see quality.tileRadius above)
else if (lite) setPaintScale(0.6);
if (liteWhy) console.info('Light mode (small pictures, still menu, simpler parked cars):', liteWhy);
// anonymous game stats (src/stats.js): only on www.linnaring.com
stats.start({ isTouch, lite, software: gpu.software, death: gfx.death, gone: IOS ? gfxLoss.gone : null, kind: CHIP, plain: !!PLAIN_WHY, lean: LEAN });
if (TURNED) stats.trouble('turned');       // (played on its side in a frame, on a phone whose screen will not turn)
watchEarly(() => mode === 'drive');
// Graphics lost in the background (Android, another app and back): the page loads again, the car where it
// was (src/gfxloss.js). Nothing of it runs in a frame.
gfxLoss.watch(canvas, {
  // (a computer's card lost while on screen: the page that loads again, and every one after, has the plain look)
  lost: (k) => { if (k === 'webgl' && document.visibilityState === 'visible') { highBad('lost'); if (RICH_TOWN || LEAN) markPlain('graphics lost'); } stats.trouble(k === 'webgl' ? 'glLost' : 'canvasLost'); },
  state: () => (mode === 'loading' || !car ? null
    : { drive: mode === 'drive', pose: car.inWater || wetAt ? null : { x: car.x, z: car.z, yaw: car.yaw, y: car.y } }),
  clue: () => ({ ...deathClue(), level: gfx.level, tex: renderer.info.memory.textures, city: CITY, bar: $('#loadbar')?.style.width, p: renderer.info.programs?.length || 0, making: (calm?.doing || '').slice(0, 80), drawing: careful?.doing.slice(0, 260) || '', slow: careful?.slowest || '', less: LIGHTER, card: String(gpu.renderer || '').slice(0, 90), warm: warm < WARM_FRAMES ? warm : 0 }),
});
const resume = gfxLoss.resume;   // { drive, pose } when this page was loaded again for that
if (resume) $('#loadmsg').textContent = 'The graphics were reset while you were away: back in a moment…';
// What the car's paint and glass mirror. Everywhere: the sky, one picture of it made here. In Rapla, with the rest of
// the richer look, the place the car drives through as well (Martin, 14 Dec 2026, of the demo whose look went there:
// "noticed also that the car has reflections too. however they are made to update with lower fps than the actual
// world"; src/reflect.js): a look round from the car, a part of it a frame, written over the sky's picture in the one
// environment every material reads. Desktops, on the graphics levels with the full shadow (`fxReflect` in applyFx);
// ?reflect=0 the sky alone (phones: the lighter look round below).
// (with the cloud band as the address set it, ?set=cloud:1: the picture is made once, a slider moved later changes the sky alone)
const skyEnv = createEnvironment(renderer, { make: makeSky, clouds: CLOUDS, cloud: sky.material.uniforms.uCloud.value, amber: sky.material.uniforms.uAmber.value, size: REFLECT_ON && !isTouch ? 512 : 256 });
// A phone's look round is lighter (Martin, 14 Dec 2026 evening: "Car reflections on phone?"): pictures of 256 pixels
// (about 8 MB on the card for both cubes), three looks in five frames (a round six times a second), and a
// thinner scene in it (REFLECT_THIN_PHONE); on the rungs with the sun's shadow at full sharpness (applyFx), which on
// a phone wait for the garage or GETTING READY (`gate` in src/quality.js), so it never starts while somebody drives.
const REFLECT_PHONE = isTouch;
// (what the northern lights do to Finland's two cities, src/north/: the light they throw on the town, and the sky as it stands now, which the car's
// mirror below and the water read; made before both. ?north=0 the sky alone)
const north = NORTH && northLook ? parts[CITY].createNorth(renderer, scene, sky, { phone: isTouch }) : null;
function northFrame(dt, elapsed) {
  const even = north.frame(dt, elapsed, lights.sun, !!waterMirror, sentNow > 0 || carSent > 0, camera);
  if (even !== DUSK.north) { DUSK.north = even; duskPut(); }
}
const reflect = REFLECT_ON || STILL_MIRROR ? createReflect(renderer, skyEnv, MIRROR, { pace: MIRROR_PACE, phone: REFLECT_PHONE, apart: MIRROR_FADE && params.get('mirrorapart') !== '0', fade: MIRROR_FADE, lazyUp: !REFLECT_PHONE && params.get('lazyup') !== '0', smallAt: MIRROR_FADE && !REFLECT_PHONE && !STILL_MIRROR && params.get('mirrorsmall') !== '0' ? 22 : 0, lag: params.get('mirrorlag') === '0' ? 0 : 2, spread: params.get('mirrorspread') === '0' ? 0 : (REFLECT_PHONE && !MIRROR_FADE) || params.get('mirrorspread') === '2' ? 2 : 3, test: params.get('mirrortest') || '', offGloss: params.get('offgloss') !== '0', even: params.get('mirroreven') !== '0', live: !!north, skyline: SKYLINE_ON ? createSkyline(() => world) : null, still: STILL_MIRROR }) : null;
HELD.by = reflect;
// (its rounds a second: halved by the hold, and halved on a computer's rung with the lighter shadow, see applyFx)
// The water's true mirror (src/world/watermirror.js; Martin, 15 Dec 2026, of a bridge over the river: "any structures in
// the water ... should also be mirrored"): a computer's, on the rungs where the car's mirror runs, six pictures a second
// faded between, two a second the first thing the hold gives up after that mirror's rate (`waterHeld`); ?watermirror=0 without. A look as thin as the car's, a little
// further out (the far bank).
const WATER_THIN = { ground: 40, far: 200, small: 0.02 };
firstDraws.looks = () => fxReflect && !!reflect;
const waterMirror = WATER_CLEAR && reflect && !STILL_MIRROR && !isTouch && params.get('watermirror') !== '0' ? createWaterMirror(renderer, { thin: WATER_THIN }) : null;
if (waterMirror) useMirror(waterMirror.U);
let waterHeld = false;
// (the first half minute on the road: src/calmin.js)
const calmIn = createCalmIn({ on: params.get('calmin') !== '0' });
function calmInStep() { if (calmIn.step(mode === 'drive' && !barOrGhost() && !readyOn, performance.now(), Math.max(driveT, openT), placedAt)) mirrorRate(); }
const waterHide = (fn) => { const skyOn = sky.visible, wOn = water.group.visible; sky.visible = false; water.group.visible = false; treesFlat(true); mp?.simple(true); try { fn(); } finally { mp?.simple(false); treesFlat(false); sky.visible = skyOn; water.group.visible = wOn; } };
const waterAside = (cam, thin, draw) => haze.aside(cam, thin, draw);
let waterDt = 1 / 60, waterT = 0;
function waterMirrorFrame(busy, left) {
  const t = performance.now(); waterDt = waterT ? Math.min(0.25, (t - waterT) / 1000) : 1 / 60; waterT = t;
  waterMirror.on = fxReflect && !watch?.active && !weighOff.water;
  // (on a timed lap of Helsinki Thunder the sea shows only in slits between walls, houses and sheds, and each picture of it was one heavy frame in twelve; Martin,
  // 26 Dec 2026: "perhaps a bit stuttery or not fully smooth")
  waterMirror.held = waterHeld || calmIn.water || (HEL && !!race?.running && mode === 'drive');
  // (no mirror for water the haze has as good as hidden: what stands past the fog's end is its colour alone)
  waterMirror.reach = scene.fog ? Math.floor(scene.fog.far) : 600;
  waterMirror.frame(scene, camera, waterHide, waterAside, busy, !reflect || reflect.did !== 0, waterDt, left);      // (not beside a look round the car)
}
function mirrorRate() { if (reflect) reflect.pace = MIRROR_PACE * (mirrorHeld || calmIn.mirror ? 0.5 : 1) * mirrorLite; }
// (and its looks at half size on a computer, whatever the speed: he, of the sharp 512-pixel looks, "the current quality of
// the mirror was super, even in full mode it does not need to be that good"; ?mirrorfull=1 sharp, half size over 80 km/h)
if (reflect?.fade && params.get('mirrorsmall') !== '0' && params.get('mirrorfull') !== '1') reflect.small = true;
// Holding the screen's refresh (src/hold.js; ?hold=0 off; Martin, 15 Dec 2026: "optimizing on the real life fps for the
// player and not just what game sends, but what player eventually sees"): while frames keep landing at the card's
// limit, a computer whose card can be timed gives up, least visible first, the car's mirror at half its rounds,
// then the frame's sharpness by 8 and by 15 % (the finish stretches it, as on phones), each judged by what
// the card did after it and given back when there is room. On any level, HIGH too: a frame shown twice is seen, a
// frame a twelfth less sharp is not. [what the options window says, giving it up, taking it back]
// The frame's sharpness in small steps where the card's pixels are the limit (src/dynres.js; ?dynres=0 off, and then the
// hold's two steps of 92 and 85 % as before; Martin, 15 Dec 2026, the fifth general win): wherever the finish runs, a
// phone and a computer whose card cannot be timed too, 5 % of the width at a time down to 70 %, judged by what each
// step bought, given back when the card has room. The governor climbs no rung while it holds the frame less sharp.
// (how many sizes of the frame's pictures are set aside for when the sharpness comes back to them, src/sized.js: a phone goes up and down three or four on a lap; none on an iPhone or a phone short of memory)
const SIZES_KEPT = params.get('sizekeep') ? +params.get('sizekeep') : tightPhone || IOS ? 0 : isTouch ? 4 : 1;
sizedBy(renderer, SIZES_KEPT);
const DYNRES = !!look && params.get('dynres') !== '0' && !(+params.get('sharp') > 0.5 && +params.get('sharp') < 1);
const dynres = DYNRES ? createDynres({ computer: SIXTY }) : null;
// (and what a place makes late is drawn less sharp from just before it the next time round, src/spotsharp.js; `?spotsharp=0`)
const spotSharp = DYNRES && params.get('spotsharp') !== '0' ? createSpotSharp() : null;
function dynresFrame(ms, js, card, budget, judge, lateAt) {
  const wait = sharpWaits();
  // (while a spot is held the steps judge nothing: its frames are on time because of it)
  dynresPut(dynres?.frame(ms, js, card, budget, judge && !(spotSharp?.cap < 1), lateAt, wait));
  if (dynres) gridSharp();
  if (spotSharp) spotPut(mode !== 'drive' ? 1 : spotSharp.frame(car.x, car.z, Math.abs(car.vx), judge && budget > 0 && ms < 1000 ? +cardLate(ms, js, card, budget, lateAt, wait && dynres.scale === dynres.top) : -1, look.scale));
}
let spotCap = 1;
// The frame as large as the canvas where the card has the time for it (src/wholeframe.js; Martin, 1 Jan 2027: "would like full quality on max perf machines, but would like mac like
// things to be good too"; `?wholeframe=0` never, `=1` always): computers whose timer can be believed, no Mac, and only a canvas whose frame is drawn smaller
const wholeFrame = !!temporal && !isTouch && DYNRES && gpuTimer.available && !/Mac/.test(navigator.platform) && !/Apple/.test(gpu.renderer) && !params.has('wholeframe') && (!navigator.webdriver || params.get('gfx') === 'auto')
  ? createWholeFrame(keptWhole(gpu.renderer)) : null;
if (look) look.whole = params.get('wholeframe') === '1' ? 1 : wholeFrame?.share || 0;
function wholePut(v) {
  if (v == null) return;
  look.whole = v;
  dynres.reset();
  console.info(`the frame ${v >= 1 ? 'as large as the canvas' : v > 0 ? 'half way to the size of the canvas' : 'smaller than the canvas again'}`);
}
function wholeFrameOn(ms, js, card, budget, judged, lateAt) {
  if (cardTrust.wrong) { wholePut(wholeFrame.blind()); return; }
  const top = gfx.level >= gfx.levels.length - 1 || gfx.mode !== 'auto';
  // (HIGH alone: another level picked by hand keeps its sharpness)
  if (gfx.mode !== 'auto' && gfx.mode !== 'high') return;
  wholePut(wholeFrame.frame(card, budget, cardLate(ms, js, card, budget, lateAt), judged && !(spotCap < 1), holdAt > 0 || dynres.scale < dynres.top || steadyPace.extra > 0 || !top, gfx.mode === 'high'));
}
// (a phone's first steps down are drawn once under the cover before a drive, a size a frame, so that not even the first time out on the road makes the frame's pictures anew)
let sizesDue = isTouch && DYNRES && SIZES_KEPT > 2 ? [0.85, 0.9, 0.95] : null;
function sizesAhead(covered) {
  if (!sizesDue) return;
  if (covered && sizesDue.length) { look.scale = sizesDue.shift(); return; }
  if (sizesDue.length === 3) return;            // (not begun)
  sizesDue = null; look.scale = Math.min(dynres.scale, spotCap);
}
function spotPut(c) {
  if (c === spotCap) return;
  spotCap = c;
  look.scale = Math.min(dynres.scale, c);
}
// (a phone that has been seen to tire, some minutes into a drive, is eased before it does, src/cool.js: on AUTO only; `?cool=0`)
const cool = DYNRES && isTouch && params.get('cool') !== '0' ? createCool() : null;
function strainFrame(ms, judged) {
  // (on AUTO alone, and not while its steady rate gives a picture twice the time)
  const changed = strain.frame(ms, judged && gfx.mode === 'auto' && !(steadyPace.extra > 0)), to = gfx.mode === 'auto' ? Math.min(strain.sharp, cool ? cool.sharp : 1) : 1;
  if (changed) console.info(`the graphics card reads ${strain.ratio.toFixed(2)} times the time there is: ${strain.useless ? 'a less sharp frame bought nothing' : `${Math.round(strain.sharp * 100)} % sharp at most`}`);
  if (dynres.top !== to) dynresPut(dynres.limit(to, 'a card far over its time'));
}
function coolFrame(ms, longest, judged, moved) {
  const auto = gfx.mode === 'auto', eased = cool.frame(ms, longest, judged && auto, moved, dynres.scale < cool.sharp - 0.07 || steadyPace.extra > 0);
  if (dynres.top !== (auto ? cool.sharp : 1)) dynresPut(dynres.limit(auto ? cool.sharp : 1, 'a phone that tires'));
  if (!eased) return;
  gfx.spare = true;
  steadyPace.ease(cool.ease > 1);
  console.info(`eased (${cool.ease}) after ${Math.round(cool.driven)} s of driving: it was seen to tire at ${Math.round(cool.known)} s`);
}
// (a race's grid: a little less sharp before the start, five seconds after our car stands on its spot, src/dynres.js `ahead`)
let gridAt = 0;
function gridSharp() {
  if (!raceMode?.pin) { gridAt = 0; return; }
  const now = performance.now();
  if (gridAt === 0) gridAt = now;
  if (gridAt < 0 || now - gridAt < 5000) return;
  gridAt = -1;
  const racers = raceMode.view()?.racers || [];
  let n = -1;
  for (let i = 0; i < racers.length; i++) if (!racers[i].out) n++;
  dynresPut(dynres.ahead(n));
}
function dynresPut(s) {
  if (s == null) return;
  look.scale = Math.min(s, spotCap);
  console.info(`sharpness: ${Math.round(s * 100)} % of the frame (${dynres.why})`);
}
const HOLD = isTouch || !gpuTimer.available || params.get('hold') === '0' ? [] : [
  // (first what nobody can see: on such a card every frame with any of the mirror's work in it is late, so that work goes into fewer frames)
  reflect && ["the mirror's work in fewer frames", () => { reflect.packed = true; }, () => { reflect.packed = false; }, () => !reflect.on],
  reflect && ['the mirror at half its rate', () => { mirrorHeld = true; mirrorRate(); }, () => { mirrorHeld = false; mirrorRate(); }],
  waterMirror && ["the water's true mirror at two pictures a second", () => { waterHeld = true; }, () => { waterHeld = false; }],
  // (a fourth: the step changes nothing now, its look's value at 0, so the hold goes past it; Martin, 20 Dec 2026, fog
  // shadows to 0 everywhere)
  HAZE && FSHADOW.on && !isTouch && ["the fog's shadows from four shells", () => { fogHeld = true; fxHoldPut(); }, () => { fogHeld = false; fxHoldPut(); }, () => !(FSHADOW.value > 0)],
  (groundMist || midMist) && ['the mist with fewer patches', () => { mistHeld = true; fxHoldPut(); }, () => { mistHeld = false; fxHoldPut(); }, () => !(groundMist?.amount > 0) && !(midMist?.amount > 0)],
  streetAir && ["the street's damp air at a third of the frame's width", () => { ambience.held = true; }, () => { ambience.held = false; }, () => !streetAir.some],
  look && !DYNRES && ['the frame 92 % as sharp', () => { look.shrink = 1 / 0.92; }, () => { look.shrink = 1; }],
  look && !DYNRES && ['the frame 85 % as sharp', () => { look.shrink = 1 / 0.85; }, () => { look.shrink = 1 / 0.92; }],
  // (last: in a crowd, other players' cars past the sixth nearest as their stand-ins; Martin, 17 Dec 2026, of a race of
  // 20 to 30 cars. Without a crowd it buys nothing and the hold gives it back as it gives back any such step)
  ['six whole cars of other players, not ten', () => { mp?.fewer(true); }, () => { mp?.fewer(false); }],
].filter(Boolean);
// (the steps before the sharpness: while the hold still has one of them to take, the sharpness's own steps (src/dynres.js)
// wait, so a timed card gives up the mirror's rate and the effects' cheaper ways first; Martin, 20 Dec 2026. Once they
// are taken, or the hold finds the card late whatever it gives up, the sharpness judges as before. They wait on the card's
// time alone, not on frames that really came late, nor once a step of theirs is taken: until 24 Dec they judged nothing at
// all meanwhile, so a frame drawn less sharp stayed so for the visit once the hold had given its own steps back)
const HOLD_FX = HOLD.findIndex((h) => /sharp|whole cars/.test(h[0]));
const holdIdle = (i) => !!HOLD[i]?.[3]?.();
function fxLeft() { for (let i = holdAt; i < HOLD_FX; i++) if (!holdIdle(i)) return true; return false; }
const sharpWaits = () => HOLD_FX > 0 && holdAt < HOLD_FX && !cardTrust.wrong && !hold.outside && !hold.resting && fxLeft();
// (the frame drawn less sharp from the start, to try on a real card: ?sharp=0.85 is 85 %, the hold then leaves it be;
// Martin's Mac in fullscreen, 15 Dec 2026, smooth only with the haze, the mirror and the wet ground all off)
const SHARP = +params.get('sharp');
if (look && SHARP > 0.5 && SHARP < 1) { look.shrink = 1 / SHARP; HOLD.length = 0; }
// (the first ones, out of sight altogether: the car's mirror and the water's. They stay taken as long as the card is late, whatever they are seen to buy)
const HOLD_UNSEEN = Math.max(0, HOLD.findIndex((h) => !/mirror/.test(h[0])));
const hold = createHold(HOLD.length, holdIdle, HOLD_UNSEEN);
let holdAt = 0;
function holdTo(m) {
  if (!m) return;
  while (holdAt < m.to) HOLD[holdAt++][1]();
  while (holdAt > m.to) HOLD[--holdAt][2]();
  dynres?.reset();
  console.info(`holding the refresh: ${m.why === 'late' ? `frames at the card's limit, ${HOLD[m.to - 1][0]}` : m.why === 'room' ? 'room again, a step given back' : m.why === 'timer' ? "the card's timer is wrong, only what nobody sees stays given up" : 'what was given up bought nothing, back but for what nobody sees'} (step ${m.to} of ${HOLD.length})`);
}
// The card's timer read more than there was time for (src/cardtrust.js): whatever went by it is given back and begun again
// from the frames themselves. But for the hold's first steps, which nobody sees: those are taken then and stay for the visit, as nothing is left to
// judge them by and a card whose timer says so has hardly a moment to spare (Martin, 28 Dec 2026, his Mac from Toomemägi to the Kaubamaja and on
// Raekoja plats: "some stutters". The timer had been left out of account, so nothing was given up at all: two frames in three at the card's
// limit, those with a bit of the mirror's work in them 5 to 9 ms longer than the rest, fifteen frames of every round where six do).
function timerWrong() {
  console.info(`the graphics card's timer reads ${cardTrust.read.toFixed(1)} ms a frame where there were ${cardTrust.had.toFixed(1)}: left out of account`);
  holdTo({ to: HOLD_UNSEEN, why: 'timer' });
  spotSharp?.forget();
  dynresPut(dynres?.afresh("the card's timer left out of account"));
}
// for the options window: what is held now and what it bought, or that nothing the game gives up helps
function holdLine() {
  if (cardTrust.wrong) return `nothing goes by that timer: it read ${cardTrust.read.toFixed(1)} ms a frame where there were ${cardTrust.had.toFixed(1)}, counting work done side by side twice${strain?.sharp < 1 ? `; it reads far over it, so ${Math.round(strain.sharp * 100)} % sharp at most` : ''}${holdAt ? `; given up all the same, out of sight: ${HOLD.slice(0, holdAt).map((h) => h[0]).join(', ')}` : ''}`;
  if (hold.outside) return 'the card is late whatever the game gives up (something outside the game: another app on the card, a recording, the computer itself)' + (holdAt ? `; given up all the same, out of sight: ${HOLD.slice(0, holdAt).map((h) => h[0]).join(', ')}` : '');
  if (!holdAt) return '';
  const g = hold.gains, a = g.find((x) => x), z = g[holdAt] || a;
  return `holding the refresh: ${HOLD.slice(0, holdAt).map((h) => h[0]).filter((h, i) => i !== holdAt - 2 || !/sharp/.test(h) || !/sharp/.test(HOLD[holdAt - 1][0])).join(', ')}${a && z ? ` (card ${a[0].toFixed(1)} to ${z[1].toFixed(1)} ms)` : ''}`;
}
// What each effect costs this card (src/weigh.js; ?weigh=1; Martin, 20 Dec 2026, after two outside reviews had guessed at
// the effects' costs: "the test for me on my mac"): standing still in DRIVE for 3 s on a computer whose card can be
// timed, each effect is switched off for a moment and on again, a value to 0 or a drawing left out, never a program
// made anew, and the card's time with it less without is its cost. The car moving, a jump or the garage breaks it off,
// everything back. The table on the screen, in the console and on COPY; `__game.weigh`. While it runs the graphics
// level, the frame rate, the hold and the sharpness steps judge nothing.
const WEIGH_ON = params.get('weigh') === '1' && !isTouch && gpuTimer.available;
// (?weightake=4&weighsettle=2: a short run, for the tests on this machine's software frames)
const weigh = WEIGH_ON ? createWeigh({ take: +params.get('weightake') || undefined, settle: +params.get('weighsettle') || undefined }) : null;
// And quietly on players' computers (Martin, the same day, "yep" to it): on one visit in three, a computer whose card can
// be timed weighs two effects picked at random behind its loading bar once the start has settled (some 3 s more under
// the bar at 60 frames a second, its frames at the full rate; 10 s at most), and the figures go to /stats ("Effect costs on players' cards"). The loading
// screen covers it, so nothing is seen blinking. `?weigh=0` never, `?weigh=quiet` every visit (and in tests).
const QUIET_WEIGH = !WEIGH_ON && !isTouch && gpuTimer.available && params.get('weigh') !== '0'
  && (params.get('weigh') === 'quiet' || (!gpu.software && !xlow && !navigator.webdriver && Math.random() < 1 / 3));
const QUIET_TEST = QUIET_WEIGH && params.get('weigh') === 'quiet';
const quiet = QUIET_WEIGH ? createWeigh({ settle: +params.get('weighsettle') || 8, take: +params.get('weightake') || 12, rounds: 3 }) : null;
const QUIET_CAP = +params.get('weighcap') || 10000;      // (a card at 30 frames a second takes some 6 s)
let quietT = 0;
const weighing = () => (weigh?.running ? weigh : quiet?.running ? quiet : null);
// (behind the bar: true while it runs, so the bar waits; it gives up after 10 s)
function quietWeigh(now) {
  if (!quiet) return false;
  if (quiet.running) {
    if (now - quietT < QUIET_CAP) return true;
    quiet.stop('too long'); console.info('the effect weigh behind the bar gave up (too long)');
    return false;
  }
  if (quietT) return false;
  quietT = now;
  const L = weighList();
  for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [L[i], L[j]] = [L[j], L[i]]; }
  if (L.length < 1) return false;
  quiet.onChange = () => {
    if (quiet.running || !quiet.result) return;
    const fx = gfx.levels[gfx.level]?.fx ?? 1;
    stats.weigh(quiet.result.items, fx);
    console.info(quiet.text(`effects weighed behind the loading bar (fx ${fx})`));
  };
  const ok = quiet.start(L.slice(0, 2));
  if (ok) console.info(`weighing ${L.slice(0, 2).map((e) => e.id).join(' and ')} behind the loading bar`);
  return ok;
}
const weighOff = { mirror: false, water: false, shadow: false };
const WEIGH_LOOK = [['fshadow', 'FOG SHADOWS'], ['lens', 'LENS STREAK'], ['shaft', 'SUN SHAFTS'], ['dof', 'LENS BLUR'],
  ['lowc', 'LOW CLOUDS'], ['ccum', 'HEAPED CLOUDS'], ['calto', 'MEDIUM CLOUDS'], ['ccir', 'HIGH CLOUDS'], ['gmist', 'LOW MIST'], ['gmmid', 'MEDIUM MIST'], ['srays', 'SUN RAYS'], ['crays', 'CLOUD SUN RAYS'],
  ['mrays', 'MIST SUN RAYS'], ['cshade', 'CLOUD SHADOWS'], ['dapple', 'SUN DAPPLE'], ['cdapple', 'CAR SUN DAPPLE'],
  ['wetk', 'WET STREETS MIRROR'], ['wets', 'WET STREETS: LONG LIGHTS'], ['creep', 'CREEPING MIST'], ['airdeep', 'STREET FADES IN LAYERS'], ['airlight', 'LIGHT IN THE DAMP AIR'], ['roofmist', 'SCARVES OVER THE ROOFS'], ['steam', 'STEAM'], ['river', 'MIST ON THE WATER'], ['flood', 'FLOODLIGHTS'], ['film', 'TARMAC MIRROR'], ['damp', 'DAMP TARMAC'], ['puddle', 'GRASS PUDDLES'], ['dew', 'DEW'], ['gloss', 'TARMAC GLOSS'],
  ['dust', 'DUST'], ['leaves', 'LEAVES'], ['carao', 'CAR SHADING'], ['carshade', 'CAR SHADE DIM'], ['cshadow', 'SHADE UNDER CARS'], ['clights', 'CAR LIGHTS'], ['clrays', 'CAR LIGHT BEAMS'], ['clstone', 'STONES IN CAR LIGHT'], ['clworld', 'LAMPS ON THE WORLD'], ['feet', "SHADE AT THINGS' FEET"], ['stone', 'STONE DEPTH'], ['corner', 'CORNER SHADE'], ['airsun', 'LIGHT BETWEEN TREES'], ['glass', 'WINDOW MIRRORS'],
  ['fgrain', 'FOG GRAIN'], ['bgrain', 'BLUR GRAIN']];
function weighList() {
  const L = [];
  for (const [k, name] of WEIGH_LOOK) {
    let v;
    try { v = lookGet(k); } catch { v = undefined; }
    if (!(v > 0) || ((k === 'wetk' || k === 'wets') && !(DAMP.rain.value > 0))) continue;
    L.push({ id: k, name, off() { lookPut(k, 0); }, on() { lookPut(k, v); } });
  }
  if (look?.glow) L.push({ id: 'glow', name: 'GLOW PASSES (and blur, shafts on them)', off() { look.glow = false; }, on() { look.glow = true; } });
  if (look?.taa) L.push({ id: 'taa', name: 'PICTURE BUILT UP OVER FRAMES', off() { look.taa = false; }, on() { look.taa = true; } });
  if (reflect && fxReflect) L.push({ id: 'mirror', name: "CAR'S MIRROR (look round)", settle: 30, off() { weighOff.mirror = true; }, on() { weighOff.mirror = false; } });
  if (waterMirror && fxReflect) L.push({ id: 'water', name: "WATER'S TRUE MIRROR", settle: 20, off() { weighOff.water = true; }, on() { weighOff.water = false; } });
  if (sunShade()) L.push({ id: 'shadow', name: "SUN'S SHADOW PASS (kept + redraws)", settle: 20, off() { weighOff.shadow = true; }, on() { weighOff.shadow = false; renderer.shadowMap.autoUpdate = true; } });
  return L;
}
let weighStill = 0, weighUi = null, weighShown = '';
function weighHead() {
  const l = gfx.levels[gfx.level];
  return `LINNARING effect weigh · ${CITY} · ${gfx.mode.toUpperCase()} level ${gfx.level + 1} of ${gfx.levels.length}${l ? ` (fx ${l.fx}, shadow ${l.shadow})` : ''} · ${innerWidth}x${innerHeight} at ${renderer.getPixelRatio().toFixed(2)} · sharp ${Math.round((look?.scale ?? 1) * 100)} % · ${gpu.renderer || 'card name hidden'}`;
}
function weighStart() {
  if (!weigh || weigh.running) return false;
  const ok = weigh.start(weighList());
  if (ok) console.info('weighing the effects: keep the car still for two to five minutes');
  return ok;
}
// (each frame: starts after 3 s standing in DRIVE, breaks off when the car moves or the page leaves DRIVE)
function weighFrame(dt) {
  if (quiet?.running) quiet.frame();
  if (!weigh) return;
  const ok = mode === 'drive' && !readyOn && !barOrGhost() && !document.hidden && !watch?.active && !bigmap?.isOpen;
  const still = ok && Math.hypot(car.vx, car.vy) < 0.3;
  if (weigh.running) {
    if (!still) { weigh.stop(ok ? 'the car moved' : 'left the drive'); weighStill = 0; } else weigh.frame();
  } else if (still && !weigh.result && weigh.why !== 'closed') { weighStill += dt; if (weighStill > 3) weighStart(); } else weighStill = 0;
  if (!weighUi) weighUi = weighPanel({ onCopy: () => navigator.clipboard?.writeText(weigh.text(weighHead())), onAgain: () => { weighStill = 0; weighStart(); }, onClose: () => { weighShown = 'closed'; } });
  if (weighShown === 'closed' && !weigh.running) return;
  const st = weigh.step;
  if (st) { weighShown = ''; weighUi.show(`WEIGHING THE EFFECTS · keep the car still\nstep ${st[0]} of ${st[1]}: ${st[2]} ${st[3] ? 'off' : 'on'}`); }
  else if (weigh.result) { const t = weigh.text(weighHead()); if (weighShown !== t) { weighShown = t; console.info(t); } weighUi.show(t, true); }
  else weighUi.show(weigh.why && weigh.why !== 'done' ? `EFFECT WEIGH broken off (${weigh.why}) · stand still 3 s to start again` : 'EFFECT WEIGH · stand still in DRIVE for 3 s to start');
}
scene.environment = reflect ? reflect.texture : skyEnv;
// The new sky's style (src/sky/styles.js; Martin, 24 Dec 2026: "couold perhaps the old sky colors be borught back to some extent?
// you can think of some totally new artsy styles aswell"): what stands outside the sky and is of its colour. The haze and what the
// look's amber draws it to, the scraps' tint, the sun's and the sky's light, the light the air throws round the sun: numbers, told
// each frame a style comes in. Once it stands, the picture the paint and all soft light are taken from is made again.
function skyTonePut(t) {
  const rgb = (c, v) => c.setRGB(v[0], v[1], v[2], THREE.SRGBColorSpace);
  rgb(HAZE_COLOR, t.haze); rgb(AMBER_FOG, t.warm); [ROSE.x, ROSE.y, ROSE.z] = t.rose; fogPut();
  rgb(lights.sun.color, t.sun); rgb(lights.hemi.color, t.hemi); rgb(lights.hemi.groundColor, t.ground);
  DUSK.sunK = t.sunK; DUSK.hemiK = t.hemiK; duskPut();
  carLights?.night(t.haze);
  if (SUN_AIR) [SUN_AIR.x, SUN_AIR.y, SUN_AIR.z] = t.air;
  if (sunRays) sunRays.air = t.air;
  if (t.ray) parts[CITY].RAYS_LIGHT?.uniforms.uRayCol.value.fromArray(t.ray);
  // (a light with less red in it than green, the northern lights' alone so far: a kart track's own fresh blades stood emerald in it beside the grey lawn. Martin
  // of Ahvenisto, 24 Dec 2026: "reduce just a touch the greenness in the world")
  const cold = Math.min(1, Math.max(0, 1 - (t.hemi[0] * t.hemiK + t.sun[0] * t.sunK) / (t.hemi[1] * t.hemiK + t.sun[1] * t.sunK)) * 5);
  BLADE_TONE[0] = 1 + 0.2 * cold; BLADE_TONE[1] = 1 - 0.28 * cold; BLADE_TONE[2] = 1 + 0.3 * cold;
}
// (and with a world's own sky on a light page, whose colours do not change: the haze and the lights of it, a haze that begins nearer where the page has none of its own, the rainbow, lit rooms)
function plainPut() {
  // (without the finish, whose film draws a night down, its light is a sixth less, or the paving stands as white as snow)
  const t = PLAIN_SKY.tone, k = PLAIN_SKY.night && !LIGHT_LOOK ? 0.84 : 1;
  skyTonePut({ ...t, sunK: t.sunK * k, hemiK: t.hemiK * k });
  if (!HAZE) scene.fog.near = 60;
  if (rainbow) rainbow.k = 1.15;
  if (PLAIN_SKY.night && LIGHT_LOOK) lookSet([['lowc', 0]]);      // (the evening's low clouds stood there as by day, and cost a phone more than all of this sky)
  if (!RICH) { TREE_LOOK.uTSat.value = PLAIN_SKY.night ? 0.6 : 0.75; TREE_LOOK.uCon.value = 0.7; }      // (the plain page's trees stood a hard green under this sky)
  if (RIGA) lookSet([['litwin', 0.7], ['lamps', 1.6]].filter(([k]) => typeof lookGet(k) === 'number'));
}
let skyPic = skyEnv;
function skyEnvAgain() {
  const was = renderer.getRenderTarget(), next = createEnvironment(renderer, { make: makeSky, amber: sky.material.uniforms.uAmber.value, size: skyPic.mipmaps[0].width });
  renderer.setRenderTarget(was);
  if (reflect) reflect.skyFrom(next); else scene.environment = DAMP.env.value = next;
  skyPic.renderTarget?.dispose(); skyPic = next;
}
// (in Estonia's cities the clouds alone are the new ones: the sky, the haze and the light keep their colours: SKY_KEPT)
if (PLAIN_SKY) plainPut();
if (newSky && !SKY_KEPT) { newSky.tones(skyTonePut, skyEnvAgain); if (skyTry) parts[CITY].createSkyPill(newSky, { touch: isTouch, first: parts[CITY].SKY_FIRST, themes: parts[CITY].SKY_THEMES, shown: () => mode === 'drive' && !driveBarUp && !bigmap?.isOpen }); }
DAMP.env.value = scene.environment;      // (pools on the tarmac and puddles mirror it too, DAMP in src/world/terrain.js)
poolGain();
if (reflect) haze.marks = true;      // (a look round the car draws only what the frame itself has drawn before, src/still.js)
scene.environmentIntensity = 0.9;
// The scene made ready for one of those looks, drawn, and put back: no sky (its own picture stands behind whatever
// is drawn), our own car out of it, every tree its flat picture, the sharp ground only within 25 m, the coarse ground's squares within 120 m and nothing that is
// small from where the look is taken or only worth drawing from near (haze.aside in src/still.js).
const REFLECT_THIN = { ground: 25, far: 120, small: 0.03 };
const REFLECT_THIN_PHONE = { ground: 15, far: 80, small: 0.05 };
// (the world as something at its place and height has it: a Helsinki tunnel's own inside one, src/world/hel/tunnels.js)
const around = (c) => (world.at === undefined ? world : world.at(c.x, c.y, c.z));
const groundUnder = (x, z) => (world?.ready(x, z) ? world.heightAt(x, z) : NaN);
// (the LEDs three times as bright in a look as in the frame at Rapla: LED_LOOK in src/fogblack.js; ?ledlook=1 as before)
const LED_GAIN = RAPLA && !/[?&]ledlook=1/.test(location.search) ? 3 : 1;
const lookRound = (cam, draw) => {
  const me = model?.group, meOn = !!me && me.visible, skyOn = sky.visible;
  if (me) me.visible = false;
  sky.visible = false;
  treesFlat(true);
  mp?.simple(true);         // (other players' cars as their stand-ins: src/net/multiplayer.js simple)
  LED_LOOK.value = LED_GAIN;
  try { haze.aside(cam, REFLECT_PHONE ? REFLECT_THIN_PHONE : REFLECT_THIN, draw); } finally { LED_LOOK.value = 1; mp?.simple(false); treesFlat(false); sky.visible = skyOn; if (me) me.visible = meOn; }
};

// The picture is drawn at the size of its own box on the page, and follows that box, not only the window's resize
// event. A friend's iPhone 15 Pro Max in Chrome, 29 Nov 2026: on opening "the car and world was stretched out
// horizontally" with the buttons right. The page sizes the picture as it loads and again on `resize`; an iPhone
// turned on its side, or laid out anew when the viewport is set (index.html, and the notch fit below), now and
// then sends that event before the new size is there, or not at all, and the picture drawn for the old shape was
// stretched over the new one. So the box itself is watched (ResizeObserver), the phone's own events are followed
// by a few later looks, and a look once a second catches whatever is left.
let viewW = 0, viewH = 0;
function fitView() {
  const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight;
  if (!(w > 0 && h > 0) || (w === viewW && h === viewH)) return;
  viewW = w; viewH = h;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
fitView();
{
  const later = () => { fitView(); for (const ms of [120, 400, 1000]) setTimeout(fitView, ms); };
  for (const ev of ['resize', 'orientationchange', 'pageshow']) addEventListener(ev, later);
  window.visualViewport?.addEventListener('resize', later);
  try { new ResizeObserver(fitView).observe(canvas); } catch { /* an old browser: the events and the look below */ }
  setInterval(fitView, 1000);
}

const input = createInput(document.body);
// GEARBOX (options, CONTROLS; Martin 5 Dec 2026: "LEave the automatic gearshift option as default and as is ... but add a
// fully manual option too. R N 1 2 etc with A and Z"): AUTOMATIC as before, A / Z picking a gear the automatic takes back
// at the shift point; or MANUAL, a lever R - N - 1 - 2 - ... on A / Z (E / Q with WASD) that never shifts by itself
// (car.hand, stickShift in src/cars/physics.js; the drag strip keeps its own lever, car.stick). Desktop only: phones stay
// automatic. Remembered per browser in kvissuroam.gearbox. A car with thrusters keeps the automatic with WASD, where Q is
// its THRUST.
let manualBox = false;
try { manualBox = !isTouch && localStorage.getItem('kvissuroam.gearbox') === 'manual'; } catch {}
function fitBox(c = car) {
  if (!c) return;
  const on = manualBox && !(input.wasd && c.spec.thrusters);
  if (on === !!c.hand) return;
  c.hand = on; c.manual = 0;
  if (!on && !c.stick) { if (c.neutral) c.gear = 1; c.neutral = false; c.stickRev = false; c.reversing = false; }
}
// a gear up / down from a key, a pad's button or a wheel's paddle: the drag strip's lever, the MANUAL lever, or a gear
// picked for the automatic
function gearBy(dir) {
  if (drag?.stick) drag.shift(dir);
  else if (car.hand) stickShift(car, dir);
  else shiftGear(car, dir);
}
// Game controllers (desktop only): gradual throttle, brake and steering from a pad or a wheel. The one
// touched last drives unless the options say KEYBOARD or CONTROLLER (src/controls/pads.js).
const pads = createPads({ enabled: !isTouch, toast: (t, ms) => hud?.toast(t, ms) });
const DRIVE_KEYS = new Set(['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'KeyW', 'KeyS', 'KeyD', 'ShiftLeft', 'ShiftRight', 'KeyQ', 'KeyX']);
addEventListener('keydown', (e) => { if (DRIVE_KEYS.has(e.code) || (e.code === 'KeyA' && input.wasd)) pads.keyUsed(); }, true);
let ctl = input.state;           // what drives the car this frame: the keys, or pads.state
const audio = createAudio();
// whether a hall one drives into (src/world/tartu/halls.js) must wait: the car is on a lap or in a race. Not once it is LAP_LEFT m off the lap's middle,
// however long the lap is still counted (300 m driven beside it): it drives into town then
const LAP_LEFT = 35, lapLeft = { d: Infinity, d2: Infinity, i: -1, t: 0 };
const hallsWait = (c) => !!(stage?.running || velo?.running) || (!!(race?.running || raceMode?.ghost || raceMode?.pin) && race.track.nearest(c.x, c.z, -1, LAP_LEFT, lapLeft).d <= LAP_LEFT);
let winbaum, adViews, kuperjanovi, kaubamaja, keskus, keskusTee, pepleri, pepVan, orident, delta, malls, driveIns = null, kuuni, vabadusLights;
let raceMode = null;               // the online race (src/race/racemode.js)
let rocketUi = null, plumes = null;               // the thrusters' tank on screen (src/rocketui.js)
// thumbs up between players: a neon sign in the receiver's back window, then a small thumb in its row there
// (bags: the cars near with thumbs received this session, ours too; colours as each sender's dot in our list)
const kudosBags = [];
const kudoNote = createKudoNote($('#hud'));
// a new outright record set in the other city (?tln=1, Martin 1 Dec 2026): a small pill, quiet while the player is on a
// clock of their own (a lap, a stage run, an online race, the velodrome, the terrace, the ERM roof) (src/recnote.js)
const recNote = createRecNote($('#hud'), { cars: CARS, busy: () => !car || !!(race?.running || stage?.running || stage?.phase === 'count' || raceMode?.ghost
  || velo?.running || velo?.on || rx?.running || speedLap?.running || towerLap?.near(car) || (ermJump && ermJump.ago < 5)) });
// this city's room full and the other's has room (Martin 2 Dec 2026): offered the other city, in the garage (DRIVE
// there, as with its track picked) and while driving (the city button's way) (src/fullnote.js)
if (TLN_FLAG) {
  // (the city offered: the first of the others, in the order they are shown, whose room is heard from and has room;
  // with two other cities since Pärnu a full Tallinn next to a full Tartu still leaves one to go to, 8 Dec 2026)
  const roomy = () => OTHERS.find((c) => board?.online(c) != null && !board.full(c)) || OTHERS[0];
  createFullNote(document.body, {
    full: () => !!mp?.full, otherFull: () => !!board?.full(roomy()), otherOnline: () => board?.online(roomy()) ?? null,
    queue: () => mp?.queuePos || 0, here: NAMES[CITY], other: () => NAMES[roomy()],
    visible: () => !document.hidden && (mode === 'menu' || (mode === 'drive' && !bigmap?.isOpen && !watch?.active)),
    go: () => { const to = roomy(); if (mode === 'menu') offTo(to, '', CITY_LAP[to], true); else if (mode === 'drive') { if (bigmap?.isOpen) closeMap(); switchCity(null, to); } },
  });
}
// each city's own circuit, as the loading screen names it on the way there
const CITY_LAP = { tartu: 'TOOMEMÄGI', tallinn: 'PIRITA-KOSE', parnu: 'AUDRU CIRCUIT', rapla: 'KART' };
const kudosColour = (id) => (id === mp?.id ? ME_COLOUR : mp?.colourOf(id) || '#ffffff');
const kudos = createKudos({ bags: () => {
  kudosBags.length = 0;
  if (!mp) return kudosBags;
  mp.kudosCars(kudosBags);
  const k = mp.myKudos;
  if (k.kn && model) kudosBags.push({ group: model.group, car: carId, n: k.kn, from: k.kf });
  for (const b of kudosBags) if (!b.colours || b.colours.length !== b.from.length) b.colours = b.from.map((k) => kudosColour(k[0]));
  return kudosBags;
} });
const WATCH_KEEP = params.get('watchkeep') === '1';   // (?watchkeep=1: a phone keeps its own surroundings while watching, as a desktop does; for tools/watch-phone-memory.cjs)
let watch = null;                  // spectator mode: the camera follows another player's car (src/spectate.js)
let watchSpec = null;              // the car the HUD shows while watching
const mapHits = [];                // the players' arrows on the minimap as last drawn (canvas pixels), to click
const ownCar = () => car;          // (for the minimap's overlay, whose own "car" is the one the map follows)
const spot = { x: 0, y: 0, z: 0, yaw: 0, vx: 0, vy: 0, yawRate: 0, hit: 0, halfLen: 2.2, halfWid: 0.9, spec: null };    // where the places build around while watching (see PLACES)
// the Raadi rally stage (src/race/raadi.js), MAJORAADI to the players: tried out behind ?raadi=1 from 23 Nov 2026 and
// open to everyone since 26 Nov (Martin: "merge to prod"). ?raadi=0 leaves it out (the old single-circuit game).
const RAADI = TARTU && params.get('raadi') !== '0';     // (Tartu's only)
// the drag strip at Ülenurme (src/race/drag.js): tried out behind ?drag=1 from 27 Nov 2026, open to everyone since
// 3 Dec 2026 (Martin: "put drag live"). ?drag=0 leaves it out.
// And one of its own in Helsinki since 26 Dec 2026, an eighth of a mile on Malmi's old runway (Martin: "perhaps a slightly
// simplified drag race here? ... just showing the last races history in some way"), its best times on LAP TIMES too (the same
// evening: "actually add then to the lap times part the malmi drag too"): src/race/dragcourse.js.
const DRAG = (TARTU || (HEL && HEL_PREVIEW)) && params.get('drag') !== '0';
// (Tallinn has no strip, but a challenge from Tartu's may come: src/race/dragcall.js; and Pärnu the same, 8 Dec 2026)
const DRAG_CALL = !TARTU && !DRAG && params.get('drag') !== '0';
// (here after a yes to a challenge from the other city: its key, said to the room on arrival; out of the address so a
// reload does not say it again)
let dchKey = DRAG && /^[a-z0-9]{8,16}$/.test(params.get('dch') || '') ? params.get('dch') : '';
if (params.has('dch')) { try { const u = new URL(location.href); u.searchParams.delete('dch'); window.history.replaceState(null, '', u); } catch { /* as it is */ } }
let drag = null, dragCall = null;
let drone = null;                // the drone flown from the car (src/drone.js)
let dragLive = null;             // who drag races at Ülenurme now, seen from anywhere in Tartu (src/race/draglive.js)
let dragLast = null;             // the strip's last race of two as this page heard it judged, for its card (raceOf)
let dragHist = null;             // the drag strip's last races: a chip at the strip and its tab of LAP TIMES (src/race/draghist.js)
let stage = null;
let velo = null;                        // the Pirita velodrome's timed lap (Tallinn, src/race/velolap.js)
let driftLast = false;                   // (Biķernieki, for H: of the two tracks that share the drift loop the car was last on a drift, not on the rallycross)
let driftRuns = null, driftT = -1e9;     // Ahvenisto's drift runs (src/race/ahvdriftlap.js), and when the car was last on one
let driftSteer = null;                     // Biķernieki's quick steering for a drift (src/race/bikdriftsteer.js)
let rx = null, rxPlace = null;          // the Audru rallycross's timed lap and its tyres (Pärnu, src/race/rxlap.js, src/world/prn/rallycross.js)
let ways = null;                        // Ahvenisto's circuit, rallycross and drift layout on their one start line: which of them the car is on (src/race/ahvtracks.js)
let onRx = false, rxAt = -1e9;          // (the car on its course last frame: body.onrx hides the circuit's panel; when it was last on it, for H)
// (Pärnu, for H: when the car was last on the rallycross's own part (rxAt) and on the circuit's own road (circAt), the
// stretch the two share and the spawn's apron not counted: audruBack. In driving time (audruT, ms): the garage does not
// count, Martin 10 Dec 2026: the rallycross, the garage, H, and the car went to the circuit)
let circAt = -1e9, audruT = 0;
let speedLap = null;                       // the Biķernieki speedway's timed lap (Riga, src/race/speedlap.js)
let onVelo = false;                     // (the car on it last frame: body.onvelo hides the Pirita-Kose lap's panel)
let veloAt = -1e9;                 // when the car was last on the velodrome (its track, turf or top: onOval), since put elsewhere
let veloRedo = false;              // put there before the velodrome was built: put again once it is (its bank under the car)
let veloGridRedo = false;          // (the same for a velodrome race's grid: put on the pin again once it is built)
// Tallinn's races are on the Pirita velodrome (Martin 3 Dec 2026, live for everyone that afternoon). ?vrace=1 in the
// address, the flag it was tried out behind, now only makes this page's start vote start the race by itself, for trying
// things out alone: no longer kept in the browser (Martin: "i am still able to start the race for myself with one vote,
// launching even without the vrace flag"), and the key it was kept under goes.
const VRACE = TALLINN && params.get('vrace') === '1';
try { localStorage.removeItem('kvissuroam.vrace'); } catch { /* no storage */ }
if (VRACE) console.info('velodrome races: a start vote starts one alone (?vrace=1)');
let droveOnce = false;                  // DRIVE pressed since the page opened: the first puts the car at a circuit,
                                        // so that circuit's tyres go on (the stored choice of a last visit, gravel, had
                                        // started Toomemägi on gravel; Martin 23 Nov: "any other cases ... both circuits")
let trackPicked = false;                // a track was picked on the start screen since the last DRIVE
if (RAADI) setUnrutted(onStage);
const atRaadi = () => RAADI && Math.hypot(car.x - 2660, car.z - 470) < 600;
// (a desktop at the Majoraadi stage: the sharp ground that any spot of the stage would load is loaded behind
// GETTING READY at its start and kept, so a run brings no new pictures onto the graphics card. Martin 26 Nov: "load
// all the things the players will see after the first turn anyway, then no surprises". Phones and the extra low
// setup keep to their memory and load it as they go). The map squares too: those that any spot of the stage would
// load are loaded and kept too, so no far houses and trees build themselves during a run either)
let stageHold = null;
// (a desktop hotlapping Tallinn's Pirita-Kose lap, Martin 1 Dec 2026: "there should not be things built or loaded ... which
// is not actually visible, or more far away". The first lap loads the map round the lap as any drive does; the map squares
// it loaded are then kept, and the lap's worn line (src/race/lapline.js keep), so from the second lap on no house, tree,
// prop or sign is let go and built again: each lap rebuilt some 30 map squares, 48 jobs and 160 a lap in all with the line
// (tools/pirita-audit.cjs). That costs next to nothing on the graphics card (338 MB after two laps against 343); the sharp
// ground is not kept (all of it round the lap was 290 MB more), so its pictures still come back one a frame as the car
// nears them. Kept while a timed lap or a race runs and for two minutes after it, while the car is near the lap. Phones
// and the extra low setup too since 2 Dec 2026 (Martin's phone, full speed through the Kloostrimetsa woods: "hitchy", 53
// of 62 hitches in 5 minutes the graphics card's; each lap there built some 21 map squares again, 1.4 M triangles and
// 56 MP of pictures, the graphics card's work after the page's; kept: 27 MB more page memory, 3 MB more on the card.)
// Pärnu's Audru circuit the same since 9 Dec 2026 (Martin: "fixes ... that apply for tartu and tallinn, but do not apply for
// pärnu"; tools/pirita-audit.cjs lap=audru: each lap after the first built the squares round it again, 39 pieces and 6 jobs,
// a Circle K and bus shelters 400 to 1100 m off), and its rallycross, which lies inside the circuit, while a lap of it runs.
// Tartu's Toomemägi lap on a computer the same since 23 Dec 2026 (Martin: "For circuits and tracks it would make sense to
// load some ahead? If the player turns somewhere else, off the track, drop some parts?"; tools/pirita-audit.cjs lap=toome:
// every lap after the first built 581 pieces again and sent 40 ground pictures, 24 megapixels, a computer's as a phone's).
// Not phones: Tartu's centre is at a phone's limit as it is.
let lapHold = null, lapFetch = null, lapHoldTill = 0;
function piritaLapping() {
  if (!race?.track?.P || (TARTU && !TOOME_HOLD)) return false;
  const now = performance.now();
  if (lapAhead() || ((race.running || raceMode?.ghost || raceMode?.pin || rx?.running || speedLap?.running) && mode === 'drive')) lapHoldTill = now + 120e3;
  if (now > lapHoldTill) return false;
  // (Tapa's autocross is a second track of Tallinn's map, 14 km from the first: the hold is round the one the car is at,
  // and there with its ground, as the track folds back on itself inside 0.5 by 0.45 km)
  const far = atFar();
  if (lapHold && lapHold.far !== far) lapHold = null;
  if (!lapHold) {
    const P = far ? RX_RULES.P : race.track.P, pts = [];
    for (let i = 0; i < P.length; i += 25) pts.push([P[i][0], P[i][1]]);
    // (the gravel loop beside Rapla's kart track with it, where the ground is fetched ahead: its lap reaches 100 m
    // further west, three tiles more)
    if (RAPLA && lapAhead()) for (let i = 0; i < RX_RULES.P.length; i += 25) pts.push([RX_RULES.P[i][0], RX_RULES.P[i][1]]);
    // (ground: the sharp ground too, see groundKept below; fetched ahead where lapAhead says so)
    // (keep: the points only keep what the first lap loaded. Where lapAhead says so they load it too, at once: Rapla's
    // first lap on a computer still loaded the map squares at the haze's end, 365 to 440 m off, trees and ground of about
    // 30 MB, after 45 s in the garage, and none on the second lap; Martin, 15 Dec 2026: "on the first lap the trees kept
    // popping up ... is there any point in loading already more of the surroundings ... when you are not yet on the track")
    lapHold = { pts, far, keep: true, ground: (groundKept && !(far && VANAMOISA)) || (far && !VANAMOISA && params.get('lapground') !== '0') ? { pts, lazy: true, r: groundR() || undefined } : null };
    lapFetch = { pts, keep: false };
  }
  // (put far from the lap, by the map or the city's spots: let go)
  if (!lapHold.pts.some(([x, z]) => Math.abs(car.x - x) < 300 && Math.abs(car.z - z) < 300)) { lapHoldTill = 0; return false; }
  return true;
}
// (?laphold=0: never, for comparing)
const LAP_HOLD = params.get('laphold');
// The Audru circuit's sharp ground is kept as well while lapping (Martin, 9 Dec 2026: "do some extensive perf, stutter and
// memory tests on the pärnu tracks"; tools/pirita-audit.cjs lap=audru). The circuit folds back on itself inside a box of
// 0.8 by 0.9 km, so its ground tiles came near, were let go and came back once or twice a lap: 66 of them, 80 megapixels of
// pictures to the graphics card on every lap of 65 s, one a frame (a phone 55 and 64). The tiles are not fetched ahead
// (`lazy`: what the first lap brought stays, src/world/terrain.js).
//   a desktop keeps all of it: no picture on a lap after the first, 190 MB more on the card (508 -> 698)
//   a phone keeps the tiles within 300 m of the lap's line: 15 megapixels a lap, 85 MB more on the card (249 -> 334; all
//     of it was 161 MB more, 150 m 38 megapixels and 8 MB, 220 m 26 and 46). A phone holds 486 MB round the lap without it
//     (tools/prn-phone-memory.cjs), Tartu's centre 870.
// Pirita's lap is a 6.7 km loop that never comes back on itself: its ground kept was 290 MB more for nothing.
// (?lapground=0: let go as elsewhere, for comparing; ?lapground=220: that many metres)
// (Rapla's kart track the same: it lies inside a box of 0.2 by 0.3 km, CLAUDE.md "a new track as compact gets the same")
// (and Toomemägi on a computer, inside a box of 0.9 by 0.8 km)
const TOOME_HOLD = TARTU && !isTouch && !xlow;
const groundKept = (PARNU || RAPLA || HML || BORN_NEW || TOOME_HOLD) && params.get('lapground') !== '0';
// Rapla's kart track on a computer: the lap's sharp ground is fetched as soon as the car is at the track, lap or no lap
// (Martin, 14 Dec 2026: "go full into the perf optimization, memory and hitches"). The track and the gravel loop lie
// inside 0.3 km, but a computer's sharp ground reaches 560 m from the camera, so tiles at the rim of that came into
// reach as the car went round its first lap: 9 ground pictures of a megapixel each to the graphics card in the middle
// of that lap, with their masks, and none after it. They are the same tiles the hold keeps from the first lap on, so
// the card holds no more than it did on a second lap; they now come while the garage is up or in a drive's first
// seconds, and a first lap sends none (tools/freeze-profile.cjs route=lap: 9 megapixels before, 0 after; the gravel
// loop's lap 10 before, its points are in the hold too). Not phones or the extra low setup (their ground reaches less
// and the hold keeps 300 m), not a weak computer once it has the phones' pictures. (?lapahead=0: as before)
// And the other laps that fold back on themselves since 23 Dec 2026, Ahvenisto, Audru and Toomemägi, but not wherever the
// car is near them, as somebody may only be driving by: when it stands at the lap's start (a track picked in the garage, its
// button or H while driving, or waiting on the line). DRIVE's own bar and GETTING READY wait for it, so a first lap has its
// map squares and its sharp ground from the line on; put or driven 300 m away from the lap, all of it is let go (above).
const LAP_AHEAD = (groundKept || TAPA || VANTAA) && !isTouch && !xlow && params.get('lapahead') !== '0';
const lapAhead = () => LAP_AHEAD && !shrinker && (RAPLA || atLapStart());
// (on a Tallinn page Tapa's autocross alone: Pirita's loop is too long for it; on Helsinki's Vantaa's kart track, 0.35 by 0.33 km)
const FAR_START = TAPA || VANTAA ? rxSpawn() : null, RX_START = RIGA ? rxSpawn() : null;      // (Biķernieki's rallycross starts beyond the circuit's line, inside its hold)
// (the Vanamõisa ringrada is 4.3 km of open road: a computer keeps its map squares on a lap, not its ground's pictures, and nothing of it comes ahead)
const atFar = () => RX_FAR && !(VANAMOISA && (isTouch || xlow)) && rxBox(car.x, car.z, 100);
// Another car that is watched, for what of the tracks is there for whoever drives them (Martin, 31 Dec 2026: "so if i watch the RX replay there are RX props shown"):
// who it is, where, and which track a replay is of (`lap`: 'toomemagi' the city's circuit, 'rx' its second track, 'speed', 'driftrun', ...; '' a player, told by
// its drive as our own car is). null: our own car. All that such a lap shows of its own asks this, and stands there from the replay's first frame, wound to wherever
const SEEN = { who: null, x: 0, z: 0, yaw: 0, lap: '', edgesOff: false };
function seenTrack() {
  const f = watch?.focus;
  if (!f) return null;
  const rp = watch.id === '~replay' ? mp?.replay?.rp : null;
  SEEN.who = rp || watch.id; SEEN.x = f.x; SEEN.z = f.z; SEEN.yaw = f.yaw;
  SEEN.lap = rp ? (rp.drag ? 'drag' : rp.track || 'other') : '';
  SEEN.edgesOff = SEEN.lap ? SEEN.lap !== 'toomemagi' : !!ways?.seen;
  return SEEN;
}
// The second tracks' glowing edges (src/world/prn/rxhalo.js; Martin 8 Dec 2026): all round on a lap of theirs, none on a circuit lap or in a race, else their own
// stretches beside the circuit's while the car is near. (Rapla's SUPERMOTO as Audru's rallycross; Ahvenisto's: src/race/ahvtracks.js)
const haloMode = (all, none, near) => (all ? 'all' : none || !near ? 'off' : 'own');
// (Biķernieki's from its spawn on, not from the line: the circuit's edges led straight past its first bend; Martin, 2 Jan 2027)
const bikRxOn = () => RIGA && !!bikernieki?.rxOn && !race?.running;
function trackHalos() {
  const L = seenTrack(), at = L || car, x = at.x, z = at.z, ours = !L, racing = ours && !!(raceMode?.ghost || raceMode?.holding);
  const all = ours ? rx.running || bikRxOn() : L.lap === 'rx', none = racing || (ours ? !!race?.running : !!L.lap);
  if (rplSm) rplSm.halo.mode(haloMode(all, none, smNear(x, z, 60)));
  if (rxPlace) rxPlace.halo.mode(haloMode(all, none, rxBox(x, z) || rxNear(x, z)));
  if (vantaa) vantaa.halo.mode(haloMode(all, none, RX_FAR && rxBox(x, z, 100)));
  if (vanamoisa) vanamoisa.halo.mode(haloMode(all, none, rxBox(x, z, 60)));
  if (tapaCross) tapaCross.halo.mode(haloMode(all, none, RX_FAR && rxBox(x, z, 100)));
  if (bikDriftHalo) bikDriftHalo.update(x, z);
  if (bikRxHalo) { bikRxHalo.update(x, z); bikRxHalo.mode(racing ? 'all' : haloMode(all, none || (ours && !!driftRuns?.drifting), rxBox(x, z) || rxNear(x, z))); }      // (Riga's races are on it)
  if (speedHalo) { speedHalo.update(x, z); speedHalo.mode(ours ? (!race?.running && !racing && speedLap?.here(x, z) ? 'all' : 'off') : L.lap === 'speed' || (!L.lap && speedLap?.here(x, z)) ? 'all' : 'off'); }
}
function atLapStart() {
  const s = RX_START && Math.abs(car.x - RX_START.x) < 60 && Math.abs(car.z - RX_START.z) < 60 ? RX_START : FAR_START || circuitPose || startPose;
  return !settling && !!s && Math.abs(car.x - s.x) < 60 && Math.abs(car.z - s.z) < 60 && Math.hypot(car.vx, car.vy) < 4;
}
// (where the sharp ground reaches 380 m, the phones' setup, which a weak desktop gets too; a desktop's reaches 560 m)
const groundR = () => +params.get('lapground') || (quality.tileRadius < 500 ? 300 : 0);
// Not on iPhones and iPads, nor on phones that say they have under 6 GB (Martin, 9 Dec 2026: his son's iPhone 13 "keeps
// refreshing/crashing when going on the racetrack", Pirita-Kose and Audru alike, "was able to drive a bit"). The hold starts
// with the timed lap, and on a phone it is about 100 MB more for as long as the laps go on: tools/phone-lap-memory.cjs, an
// iPhone 13 on a timed lap, 703 MB round Pirita-Kose against 610 without it, 665 round Audru against 560 (its sharp ground,
// 85 MB of the card). Safari and every browser on an iPhone reload the page when it holds too much, and Tartu's centre
// already takes it to about 800; an iPhone gets the map squares and the ground built again each lap instead (the hitches
// of the Kloostrimetsa woods, 2 Dec, were an 8 GB Android's, which keeps the hold). (?laphold=1: held on any device)
const piritaHold = () => (LAP_HOLD !== '0' && (LAP_HOLD === '1' || !tightPhone) && piritaLapping() ? (lapAhead() ? lapFetch : lapHold) : null);
// (what goes by itself as the car leaves it stays by the lap the same way: Tartu's measured pavements, 107 pieces and 19 MB made
// again on every Toomemägi lap; 24 Dec 2026, tools/pirita-audit.cjs lap=toome)
function byLapKept(x, z, r) {
  const h = piritaHold();
  if (h) for (const p of h.pts) if (Math.abs(p[0] - x) < r && Math.abs(p[1] - z) < r) return true;
  return false;
}
function groundHold() {
  if (!stage || !atRaadi()) return piritaHold();
  if (isTouch || xlow || !atRaadi()) return null;
  if (!stageHold) {
    const { pts, start, finish } = stage.data, at = [];
    for (let i = start; i < finish; i += 20) at.push(pts[i]);
    at.push(pts[finish]);
    stageHold = { pts: at };
  }
  return stageHold;
}
const stageBusy = () => !!stage && (stage.phase === 'count' || stage.phase === 'run');
// (the map squares under the Majoraadi stage, kept while it is built behind the loading bar: stage.prebuild in
// src/race/raadi.js, settleBehindBar; the first entry is what the frame keeps besides)
const STAGE_KEEP = [null, { x: 2650, z: 490, r: 400 }];
const keepStage = (h) => { if (!stage?.prebuilding) return h; STAGE_KEEP[0] = h; return STAGE_KEEP; };
let hmlTrack = null, tapaCross = null, vantaa = null, vanamoisa = null, thunder = null, raketti = null, bikernieki = null, bikGate = null, bikRxHalo = null, bikDriftHalo = null, speedHalo = null, speedway = null, between = null, helMetro = null, skywheel = null, helRails = null, helStations = null, helQuays = null, helTunnels = null, rigaRiver = null, railLines = null, tramTunnel = null;
let alive = null, hmlTown = null, hmlWalks = null, hmlParts = null, hmlKerbs = null, nature = null, eePlaces = null;
let tapaRails = null;
let portal = null;      // (the portal over the highway where the town at a city's end begins, src/world/portal.js: Rõngu past Tartu, under ?fin=1)
let ronguMarks = null;                             // (Rõngu's church, castle ruin and song stage: src/world/rongu/marks.js, a Tartu page under ?fin=1)
let laululava = null, laululavaFile = null;      // (Tartu's song festival grounds from Blender, src/world/tartu/laululava.js, under ?fin=1 only)
let rigaParts = null, rigaOld = null, rigaTimber = null, rigaPetals = null, tartuKerbs = null, tartuParts = null, tartuMarks = null, prnGreens = null, prnYards = null;      // (a town's measured kerbs and its houses' parts, under ?fin=1 only: Tartu's centre and Karlova, all of Pärnu's town)
let roadWear = null;
let trackWoods = null, rplShade = null, rplGreen = null, rplKart = null, rplSm = null, rplHome = null, rplTown = [], audruPlace = null, prnHome = null, prnPits = null, prnPaddock = null, prnEntry = null, audruFar = null, prnBeach = null, prnMud = null, prnOldTown = null, prnCentre = null, prnRiver = null, prnRuutli = null, prnAkadeemia = null, prnKuninga = null, prnLouna = null, prnNikolai = null, prnLounaEast = null, prnSupeluse = null, prnTammsaare = null, prnPuha = null, prnRaekoda = null, prnRuutliEast = null, prnHaigla = null, prnRiiaMnt = null, prnPapsaare = null, prnPortArtur = null, prnLai = null, prnVillas = null, prnPlaces = null, prnKuursaal = null, prnSild = null, prnRaama = null, prnRaamaSild = null, prnPlaces2 = null, prnFronts = null, fuel = null, stores = null, pirita = null, toomeLine = null, centreMarks = null, cityWalls = null, raeplats = null, remaster = null, pave = null, gates = null, toompea = null, castle = null, kiek = null, toomkirik = null, margareeta = null, kadriorg = null, kadripalace = null, kumu = null, lennusadam = null, patarei = null, iglupark = null, noblessner = null, marinas = null, noblessnerFronts = null, lauluvaljak = null, vabaduse = null, teletorn = null, stadiumTower = null, tower = null, piritaKlooster = null, linnahall = null, rocca = null, oleviste = null, niguliste = null, peetriKopli = null, laike = null, airport = null, fkKart = null, roccaKeskus = null, ulemisteKeskus = null, haabersti = null, kristiineKeskus = null, pikakari = null, kadaka = null, tartuMntSide = null, peetriRow = null, laagri = null, linnahallPark = null, piritaTee = null, kopliLiinid = null, ulemisteT1 = null, velodroom = null, nommeTurg = null, selver = null, linnahallGate = null, linnahallAround = null, vegtind = null, ferries = null, peetriSelver = null, peetriNorth = null, fahle = null, sikupilli = null, jarvevana = null, estoniaPst = null, ravala = null, kanga = null, liivalaia = null, tartuPronksi = null, peetriEast = null, peetriSouth = null;
let carShade = null;                 // the soft shade under every car (src/cars/carshade.js; ?fin=1)
const NO_CARS = [];
let world, terrain, water, edge, hud, skids, smoke, bigmap, race, mp, board, props, trackside, trackKerbs, people, janese, aksi, karkna, angerja, pootsmani, pootsmani12, kvissentali, raekoda, sireli, coop, jaaaeg, discgolf, janeseMaja, arhitekti, elva, vanemuise, korve, korve2, korve3, korve4, haridus10, katoliku, katoliku2, veskiFronts, riia, teatri, kontserdimaja, noela, raadi, raadi2, raadi3, raadi4, louna, louna2, louna3, louna4, louna5, turu, turu2, turu3, turu4, turu5, turu6, laiFronts, riia2, riia3, riia4, riia5, riia6, riia7, ravila, ravila2, ravila3, kaluri, isaJaPoeg, astelpaju, parked, kuperjanovi2, ulikooli, kvissentali2, arukula, ulikooli2, road3, ulikooli3, ulikooli4, ulikooli5, ulikooliPaint, lennujaam, lennuakadeemia, ulenurme, narva, ulenurmeKonsum, ulenurmePaint, erm, kaupmehe, raadiManor, narva2, vaksali, narva3, narva4, narva5, narva6, narva7, raadiPark, raadiStart, aovere, aovere2, aovere3, aoverePaint, rehetare, rattasepa;
let busStops = null;                 // shelters at every bus stop (src/world/busstops.js)
const withStops = params.get('busstops') !== '0';      // (Tallinn's too since 30 Nov 2026: loadBusStops)
let propThin = null;                // the crowded lights and poles src/world/propspacing.js left out (for tests)
let SPOTS = [];                   // the big map's named spots (this city's)
let hop = null;                   // the speed a car takes along through the gate at Biķernieki (gateGo)
let dropping = false, dropHold = null;     // (dropHold: the map squares round a map drop's target, kept while it is read)
let ermJump = null, ermMark = null, jumpBoard = null, towerLap = null, towerBoard = null;
const ordinalOf = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? 'TH' : ['TH', 'ST', 'ND', 'RD'][n % 10] || 'TH'}`;
let car = null, model = null, carId = localStorage.getItem('kvissuroam.car') || 'w201';
// (cars not shown to anyone yet, HIDDEN_CARS in specs.js: only in stealth mode, ?off=100)
// (and on a test server on this computer with ?hidden=1: tools/rocket-online-test.mjs)
const showHidden = /^(localhost|127\.0\.0\.1)$/.test(location.hostname) && new URLSearchParams(location.search).get('hidden') === '1';
// (and those of FIN_CARS on a page with ?fin=1, on no other: not in stealth mode either)
const carShown = (id) => showHidden || !carHidden(id, FIN_FLAG) || (STEALTH && !FIN_CARS.includes(id));
const CAR_ORDER = CAR_ORDER_ALL.filter(carShown), CAR_GROUPS = CAR_GROUPS_ALL.map((g) => ({ ...g, ids: g.ids.filter(carShown) })).filter((g) => g.ids.length);
if (!CARS[carId] || !carShown(carId)) carId = 'w201';
let mode = 'loading';            // loading | menu | drive
let buildCarModel = null, carModels = null;
let startPose;
let pfData = null;               // Merivälja tee and Pirita tee's other carriageway by the lap (src/world/tln/piritafar.js)
let startSpots = null;
let circuitPose = null;            // Pärnu: the AUDRU CIRCUIT button's spot, before the circuit's last corner (the start is the junction)            // where the start puts the car when its spot is busy (src/race/startslots.js)
let lane = null;                  // the start lane: a car just put on the start passes through the others in it (src/race/startlane.js)
let startGates = null;            // the stretch before each lap's line, where a standing car is in nobody's way (src/race/gatezone.js)
// the start's spot, or with other cars on it a free one near it (Martin 24 Nov: with ~70 online everyone was put on
// the one spot and the pushing apart sent cars up the park wall)
function freeStart() {
  if (!mp || !startSpots) return startPose;
  const s = pickSlot(startSpots, mp.carsNear);
  return s === startSpots[0] ? startPose : { x: s.x, z: s.z, yaw: s.yaw };
}
const history = [];              // recent safe poses for "back to last intact spot"
let histTimer = 0;
let wetAt = null;                // where and when the car went into the water: { x, z, t }
// the car's going into the water: its splash and the sound of it (Martin, 17 Dec 2026: "fallin into a river or lake or
// pond, should result in splash"), once as it goes in; the points are written in this frame and flown by the card
function waterPlunge(c) {
  if (!plunges) return;
  const fx = Math.sin(c.yaw), fz = -Math.cos(c.yaw), sx = Math.cos(c.yaw), sz = Math.sin(c.yaw);
  const hard = plunges.plunge(c.x, c.waterLevel, c.z, fx * c.vx + sx * c.vy, fz * c.vx + sz * c.vy, c.waterIn || 0, c.halfLen, c.halfWid, fx, fz);
  if (hard > 0) audio.plunge(hard);
}
// (and through a pool's shallow water, src/world/tartu/halls.js: a splash as it goes in, less of one as it goes along)
function wadeSplash(c, y, first) {
  if (!plunges) return;
  const k = first ? 1 : 0.45, fx = Math.sin(c.yaw), fz = -Math.cos(c.yaw), sx = Math.cos(c.yaw), sz = Math.sin(c.yaw);
  const hard = plunges.plunge(c.x, y, c.z, (fx * c.vx + sx * c.vy) * k, (fz * c.vx + sz * c.vy) * k, 0, c.halfLen, c.halfWid, fx, fz);
  if (first && hard > 0) audio.plunge(hard * 0.6);
}
let wreckAt = null;              // where and when the car crashed hard into a wall (cars/crash.js), while it is being thrown over
let camYaw = 0, menuAngle = 2.5;
const liftCam = { k: 0, a: 0, t: 0, w: 0, dir: 1 }, liftPos = new THREE.Vector3(), liftLook = new THREE.Vector3();   // the TV tower lift's turning view (frame)
let camRoof = 0;   // 0..1: how far the chase rig has come in under a tunnel's ceiling (eased)
let camDist = 6.4, camY = 0, camSlope = 0, camSnap = true, camSwoop = 0, camTop0 = 0;   // chase rig, eased; camSnap: jump straight to the car; camSwoop: seconds left of the glide in from the menu view
const camPos = new THREE.Vector3(), camLook = new THREE.Vector3();
// waiting on the drag strip's line: the raised view that looks round (see the camera in the frame loop); k its weight
const dragWait = { k: 0, t: 0, x: 0, z: 0, ox: 0, oz: 0, yaw: 0 }, dragWaitPos = new THREE.Vector3(), dragWaitLook = new THREE.Vector3();
let intro = null, introFocus = null;   // drone flyover behind the opening menu
const dronePos = new THREE.Vector3(), droneLook = new THREE.Vector3();
let flyIn = null;                // the one second flight from the drone to the chase camera
// Phones get no drone: a still picture of it behind the opening menu, nothing drawn in 3D until DRIVE,
// and then straight to the car (the drone, and even a still drone view, stuttered there and ran an
// iPhone out of memory). ?fixedintro holds the desktop drone on one view (shot=0..1 along its loop):
// that is how the old public/menu-still.jpg was made (now ?stillcam: tools/menu-stills.mjs).
const fixedIntro = params.has('fixedintro');
let still = lite && !params.has('drive');
// phones: pictures go to the graphics card at most a megapixel, and the canvas a picture was painted
// on is let go once the card has it (an iPhone reloaded the page from lack of memory once today's
// hand-built streets were in): see world/phonetex.js. ?smalltex tries it on a desktop, ?smalltex=0 turns
// it off, ?smalltex=keep only makes the pictures smaller.
// iPhones and phones under 6 GB (tightPhone) let painted pictures rest nearer and bring them back nearer (Martin, 10 Dec
// 2026: his son's iPhone 13 reloading on the Toomemägi lap). The lap folds round Tartu's centre, so it never gets 650 m
// from most of what it passes and nothing rested: an emulated iPhone 13 held 930 to 970 MB on a timed lap there
// (tools/phone-lap-memory.cjs track=toome), against about 820 for the perf check's drive through the centre. Rested
// over 520 m and woken within 340, the card held 40 MB less; a picture comes back a little more often (one at a time,
// 120 ms apart). The sharp ground the same way: let go 120 m past where it loads, not 260 (terrain.js tilePad).
// (?restat=650&wakeat=420 and ?tilepad=260: as elsewhere, for comparing)
const tightRest = tightPhone ? { restAt: 520, wakeAt: 340 } : {};
if (params.has('restat')) Object.assign(tightRest, { restAt: +params.get('restat'), wakeAt: +params.get('wakeat') || 420 });
let shrinker = (lite || params.has('smalltex')) && params.get('smalltex') !== '0'
  ? createPhoneTextures(renderer, { release: params.get('smalltex') !== 'keep', rest: params.get('rest') !== '0', ...tightRest }) : null;   // (?rest=0: pictures of places left behind stay on the card)
// (and the page's own copy of the houses, the far ground and the lap's kerbs let go once the card has them: cardonly.js)
setCardOnly(!!shrinker);
setFarPlaces(!!shrinker && PARNU);       // (Audru's circuit rests while a phone is in the town: src/world/farplace.js)
if (cloudPass) void cloudPass.ready;      // (the 3D clouds' noise made now, behind the loading bar, and sent by sendTex, which reads `shrinker`)
setFrontPacking(renderer, { pack: params.get('packfront') !== '0', kind: params.get('packkind') || '', paint: params.get('paper') !== '0' });   // (the painted house fronts packed for the card, a phone's too since 23 Dec 2026: src/world/packfront.js)
const part = { build: 0, draw: 0 };   // ms a frame of queued building work, and of handing the drawing to the graphics card (running averages, for the readout)
let pace = 16.7;                 // the usual frame time in ms, for the building work's share of a frame
let xlowRun = 0, xlowWas = 0; // seconds of driving on the two lowest levels, or above them (the mark for extra low at the next start)
let lowSince = 0;                // since when auto graphics has been below full sharpness (desktops; see liteLate)
const liteLate = !isTouch && params.get('lite') !== '0' && params.get('smalltex') !== '0';
// Behind the still picture the game warms up, unseen: a few frames are drawn from beside the car, each
// reaching further, so the pictures and models of the start go to the graphics card a few at a time
// (not all in the first frame after DRIVE), and their canvases are let go while the menu is still up.
const WARM_FRAMES = 20;
let warm = 0, warmSkip = 0, pickTimer = 0;
// DRIVE pressed before that warm-up is through: the menu picture stays up, saying so, until the graphics
// card has drawn the last warm-up frame (or 40 s have gone). On an old computer the card needs many
// seconds for the first whole picture, and the game used to start at once: an empty picture with the car
// already driving (Martin's 2019 MacBook Air, 21 Nov 2026). Each warm-up frame also waits for the card to
// finish the one before (createLag in quality.js). Test runs start at once, as before (?warmgate tries it).
const warmGate = lag.available && params.get('warmgate') !== '0' && (!navigator.webdriver || params.has('warmgate'));
let readyWait = 0;               // when DRIVE was pressed during the warm-up (0: not waiting)
// After the warm-up frames, every shader of everything in the scene (seen from the start or not: the near
// versions of cars and houses, other players' cars, signs and lights that come on later) is compiled and its
// first use made, behind the menu. On an iPhone each of them was otherwise a wait of a tenth of a second or
// more in the frame that first drew it, several at once a freeze of 1 s and more in the first minutes of a
// drive (24 Nov 2026, /stats: 172 of 235 phone freezes drew new shaders). See firstUse in src/warm.js.
const WARM_KINDS = params.get('warmkinds') !== '0', CAR_PROBES = params.get('carkinds') !== '0';
let sceneShaders = null;           // null: not begun; a promise while compiling; true when done
// A phone asks for them a few at a time, before its warm-up frames and after them (`calm` in src/warm.js; ?calmstart=0 all at once, as before)
const CALM = isTouch && still && params.get('calmstart') !== '0';
let calm = null, calmProbes = null;
// And its first drawings bring a little each, with a note of what is being drawn; after a page that lost its graphics each new thing by itself
// (src/careful.js; ?careful=0 never, ?careful=1 so from the first page on)
const careful = !CALM || params.get('careful') === '0' ? null : createCareful({ renderer, scene, send: (t) => sendTex(t), each: params.get('careful') === '1' || !!(gfxLoss.gone && !gfxLoss.gone.away) || (EARLY > 0 && !IOS) || notDrawn().length > 0 });
window.__careful = careful;                       // (tools/careful-test.mjs)
// a warm-up frame ends: drawn again when it left something for the next one. (After a loss it goes on noting each new thing until the road opens)
function warmDone() {
  if (!careful?.on) return;
  if (careful.end() && warm > 0) warm--;
  else if (warm >= WARM_FRAMES) { careful.begin(false); if (!careful.each) careful.stop(); if (careful.without || LIGHTER || gfx.gaveWay) sayWithout(careful.without); }
}
// what the card died of on an earlier page is drawn plain or not at all, or the page has less of the look (src/lighter.js): said once, small, in the garage (a
// player can send it on), with a way back to the whole look
function sayWithout(what) {
  const p = document.createElement('p');
  p.id = 'without';
  p.textContent = [what && `Lighter where this phone's graphics stopped: ${what}`, LIGHTER && (IOS ? 'The browser closed the game several times today, so it opens with a simpler look for now.' : 'This phone\'s graphics stopped several times, so the game opens with a simpler look today.'),
    gfx.gaveWay && `The game closed itself on GRAPHICS ${gfx.gaveWay.toUpperCase()}: it is back on AUTO, which goes easier on this device.`].filter(Boolean).join(' ');
  p.style.cssText = 'position:fixed;left:8px;right:8px;top:2px;margin:0;z-index:60;font-size:9px;line-height:1.25;color:#fff;opacity:.8;pointer-events:none;text-align:center;text-shadow:0 1px 3px #000';
  if (LIGHTER) {
    const b = document.createElement('button');
    b.textContent = 'TRY THE WHOLE LOOK';
    b.style.cssText = 'pointer-events:auto;margin-left:8px;padding:4px 10px;border:1px solid currentColor;border-radius:9px;background:rgba(27,15,46,.7);color:inherit;font:inherit;letter-spacing:.05em';
    b.addEventListener('click', wholeLook, { once: true });
    p.append(b);
  }
  document.body.append(p);
  const id = setInterval(() => { if (mode === 'drive') { clearInterval(id); p.remove(); } }, 1000);
}
function calmFrame() {                       // once a frame until all are made
  if (!CALM || sceneShaders === true || mode === 'loading' || !world.ready(car.x, car.z)) return;
  calm ||= warmer.calm(() => (warm < WARM_FRAMES && still ? [scene]      // (the warm-up frames in between, then what is not in the scene)
    : [scene, ...(calmProbes ||= [WARM_KINDS && kindProbes(), CAR_PROBES && carKindProbes(carModels?.oddKinds?.() || [])].filter(Boolean))]), { each: EARLY ? 1 : 2 });
  if (calm.step() && calmProbes && (jobs.pending === 0 || !still)) sceneShaders = true;
}
function shadersReady() {
  if (CALM || sceneShaders === true) return sceneShaders === true;
  if (!sceneShaders) {
    // (and the kinds of plain material the places along the way bring later: src/warmkinds.js)
    // (and every kind of surface the cars are made of, other players' too: src/cars/carkinds.js)
    try { sceneShaders = Promise.all([warmer.ready(scene), WARM_KINDS ? warmer.ready(kindProbes()) : null, CAR_PROBES ? warmer.ready(carKindProbes(carModels?.oddKinds?.() || [])) : null]).then(() => { sceneShaders = true; }, () => { sceneShaders = true; }); } catch { sceneShaders = true; }
  }
  return sceneShaders === true;
}
// (being built still, on a computer whose garage was shown at its bar's cap: DRIVE's own bar waits for them too)
const shadersLeft = () => !CALM && sceneShaders !== null && sceneShaders !== true;
const warmedUp = () => warm >= WARM_FRAMES && lag.behind === 0 && shadersReady();
// A program, once made, is kept for the page's life (the night of 17 Dec 2026, Martin's Xiaomi at Toomemägi: "12 building"
// hitches, "19 of them in the first 30 s after a start"). three.js lets a program go when the last material that used it
// is let go, and makes it again for the next such material. A phone that DRIVEs off to a lap lets the garage's map
// squares go, and with them the ground's program, the heaviest of all (47 KB of source after its defines): it was made
// again 2 s into the drive, out on the road, by the warmer or in a drawing, and on a phone with no parallel compile that
// is a hitch of a tenth of a second and more. So each new program is held once more than three.js holds it (its
// usedTimes), and a material let go no longer takes its program along. Programs are counted on the card's side only
// (some 130 a page, the same kinds a page would make again anyway). `?pinprogs=0` the old way.
const PIN_PROGS = params.get('pinprogs') !== '0';
const pinned = new WeakSet();
let pinnedN = -1;
const plainUniforms = createPlainUniforms(renderer);      // (src/uniformcache.js)
function pinPrograms() {
  const ps = renderer.info.programs || [];
  for (const p of ps) if (!pinned.has(p)) { pinned.add(p); p.usedTimes++; }
  pinnedN = ps.length;
}
// Which shader programs a drawing made (Martin, 18 Dec 2026, "1 hitch going over the pirita river on desktop high":
// "200 ms drawing (2 new shaders)", which a flown lap with the drawing on did not make; so the hitch line names them):
// each new program by the material or the piece that uses it, "shadow" for the sun's shadow pass's own. Only in a
// frame that made one, which is a hitch already: a walk over the scene there costs a millisecond or two.
function shaderNames(progs0) {
  const ps = renderer.info.programs || [], fresh = new Set(ps.slice(progs0)), names = new Map();
  if (!fresh.size) return '';
  scene.traverse((o) => {
    for (const m of [o.material].flat()) {
      const pr = m && renderer.properties.get(m).currentProgram;
      if (pr && fresh.has(pr) && !names.has(pr)) names.set(pr, (m.name || o.name || o.parent?.name || m.type).slice(0, 40));
    }
  });
  return [...fresh].map((pr) => names.get(pr) || (pr.cacheKey?.startsWith('depth') || pr.cacheKey?.startsWith('distance') ? `shadow ${pr.name || ''}`.trim() : pr.name || '?')).join(', ');
}
function showReady() {
  const b = $('#drive b');
  if (!readyWait) { if (b.dataset.was) { b.textContent = b.dataset.was; delete b.dataset.was; } return; }
  b.dataset.was ||= b.textContent;
  b.textContent = `GETTING READY ${Math.round(100 * Math.min(warm, WARM_FRAMES - 1) / WARM_FRAMES)}%`;
}
// GETTING READY while driving: the spot the car was just put on is still coming. Shown at once on a click
// on the city map (reading that part of the map can take a second or more, and with nothing on the screen
// a player clicks again and again: Martin's son, 21 Nov 2026), and after H, R or a map jump for as long as
// the map under the car is not there yet or pictures of the place are on their way back to the graphics
// card (phones: world/phonetex.js). The car can be driven meanwhile.
const readyEl = $('#getready');
let readyOn = 0, readyMost = 0;   // when it came up (0: not shown), and the most pictures that were waiting
let readyAll = false;             // and it waits for the queued building work and the things held back as well
let readyCap = 15000, readyRound = false;   // (how long it waits for that at most; and the scene drawn round the car at its end)
function getReady(all = false, cap = 15000) {
  if (!readyOn) { readyMost = 0; readyAll = false; readyCap = cap; readyEl.textContent = 'GETTING READY'; readyEl.classList.add('show'); }
  else if (all && !readyAll) readyCap = cap;
  else if (all) readyCap = Math.max(readyCap, cap);
  readyOn = performance.now();
  readyAll ||= all;
}
function getReadyStep(now) {
  const left = shrinker?.pending || 0;
  readyMost = Math.max(readyMost, left);
  // (all: as long as building work is queued or things are held back from the picture, 15 s at most)
  // (and while the shaders of another shadow setting are made ready: see `gate` in src/quality.js)
  // (and over the first frames drawn at the new spot: whatever of it was never drawn before goes to the graphics card
  // in them, and a long one of those came just after GETTING READY had gone, a hitch felt in the first seconds; Martin,
  // 29 Nov 2026, a map spot in Tallinn: 817 ms. What can be is sent ahead of that: see sendAhead)
  const busy = dropping || respawning || left > 0 || drawnSincePlaced < 3 || !world.ready(car.x, car.z) || gfx.switching || (readyAll && now - readyOn < readyCap && (jobs.pending > 0 || warmer.waiting > 0 || warmer.unbuilt > 0 || firstDraws.waiting > 0 || terrain?.pending() > 0));
  // (a far move's last step under it: the scene round the car drawn once each way, as at the start, phones too: see drawRound)
  if (!busy && readyRound && now - readyOn > 600) { readyRound = false; rounded = false; drawRound(true); return; }
  if ((!busy && now - readyOn > 600) || now - readyOn > 20000) { readyOn = 0; readyAll = false; readyRound = false; readyEl.classList.remove('show'); return; }
  const text = readyMost > 3 && !dropping ? `GETTING READY ${Math.round(100 * (1 - left / readyMost))}%` : 'GETTING READY';
  if (readyEl.textContent !== text) readyEl.textContent = text;
}
// (on phones the car's name sits small under the GAS and BRAKE buttons, not under the rev counter)
if (isTouch) $('#touch .pad.right').appendChild($('#carname'));
document.body.classList.toggle('still', still);
let launch = null;               // 0-100 km/h stopwatch
let susK = 0;                     // how much of the body's lean the drawn wheels take (src/cars/suspension.js)
let tunnel = 0, tunnelShown = -1;  // high speed tunnel vision, 0..1
const tunnelEl = document.createElement('div');
tunnelEl.id = 'tunnel';
document.body.appendChild(tunnelEl);

// the loading bar: the real figure and how far it may creep meanwhile (index.html __bar, moved by the browser)
const barTo = (real, ceil, secs) => { if (window.__bar) window.__bar(real, ceil, secs); else $('#loadbar').style.width = `${Math.round(real)}%`; };
// The loading screen goes only once its bar has run to its end, a quarter second (Martin, 16 Dec 2026: "occasionally the
// game actually opens when the loading bar shows around 85% ... a very quick check and transition to 100% just a
// millisecond before the garage opens"). What is under it goes on meanwhile.
function finishBar(then) {
  const L = $('#loading');
  if (L.classList.contains('hidden')) { then?.(); return; }
  barTo(100, 100, 0.12);
  setTimeout(() => { L.classList.add('hidden'); then?.(); }, 330);
}
async function boot() {
  // (another tab plays: nothing is loaded until CONTINUE HERE, or until that tab is closed and this one is in front)
  if (!(await oneTab.first)) { standAside(); await new Promise((go) => { bootWait = go; }); }
  if (look) look.warm();           // (the finish's own programs made ready behind the loading screen: src/look.js)
  world = await loadWorldData((p) => { barTo(p * 55, p < 1 ? p * 55 + 14 : 70, p < 1 ? 5 : 4); });
  forged.world = world;
  // (Tallinn's shelters: their file, while the rest is set up; and the pieces Blender made for Tartu's hand-made places)
  const stopsReady = Promise.all([withStops && loadBusStops(), TOWN_PREVIEW && kitFile(), TOOME_PREVIEW && rowsFile(isTouch), TOWN_PREVIEW && askWallGrain(), kerbPictures()]);
  // (the laps' woods: where they are and their ground, fetched now and waited for behind the loading bar, so the wood
  // floor is built in the garage and nothing of it while lapping: src/world/trackwoods.js)
  const walksReady = HML ? walksFile() : RPL_PREVIEW ? walksFile(`${DATA}${TOWN_DIR}/walks.bin`) : TOWN_PREVIEW && !BORN_NEW && (!TALLINN || ATTACHED) ? walksList(`${DATA}${TOWN_DIR}/walks/`) : null;     // (Hämeenlinna's kerbs, and under ?fin=1 Tartu's and Pärnu's, a map square at a time, and Rapla's: asked for with the map; Tallinn's are its base map's, src/world/tln/pave.js, but for Tapa's at the end of its road)
  const woodsReady = TRACK_WOODS ? loadTrackWoods(DATA, { phone: isTouch || !!xlow, tight: tightPhone }).catch((err) => { console.warn('track woods', err); return null; }) : null;
  $('#attribution').textContent = `Map data: ${world.meta.attribution}. Street furniture: © Mapillary, CC BY-SA. Shops${TOWN_GREEN ? ' and land use' : ''}: © OpenStreetMap contributors, ODbL${HML ? `. Ahvenisto's rallycross redrawn from a 3D model by ${AHVRX_MODEL.by}, ${AHVRX_MODEL.licence}` : ''}`;
  try {
    carModels = await import('./cars/models/index.js');
    ({ buildCarModel } = carModels);
    // (a car's shaders compiled and its textures sent to the graphics card, one a frame, before it is shown)
    // (and the first use of its shader programs made ahead, a program a frame: see firstUse in src/warm.js)
    // (and its model: see toCard, whose own one-pixel drawing is made ready here, behind the loading screen)
    { const g = new THREE.PlaneGeometry(1, 1); sendBuffer(g.attributes.position, '', null, g.index, g); g.dispose(); }
    carModels.setCarWarmer(async (obj) => {
      await warmer.ready(obj);
      await toCard(obj);
    });
  } catch (err) {
    console.warn('Detailed car models unavailable, using placeholders', err);
  }
  if (TARTU) {                                  // (Tartu's hand-made roads and house colours: none in Tallinn)
  world.vectors.areas = [...(world.vectors.areas || []), ...pavedPatches()];      // rounded kerbs on the lap
  world.vectors.overPaint = [...(world.vectors.overPaint || []), ...cornerOverPaint(), ...junctionOverPaint()];   // and the kerb line round them
  }
  snapRoadsToTrack(world.vectors);
  if (TARTU) {
  valliWalls(world.vectors);
  emajoeVectors(world.vectors);                 // own lane lines and garden wall on Emajõe
  veskiRoads(world.vectors);                    // Veski paints its own line beside the red lane (after emajoeVectors, which starts the list of such stretches)
  kroonuaiaRoads(world.vectors);               // Kroonuaia and the Jakobi hill paint their own lines
  raadiClearing(world); raadiParkTrees(world);
  if (RONGU) ronguMarks = await import('./world/rongu/marks.js');
  if (TOOME_PREVIEW) { laululavaFile = await import('./world/tartu/laululava.js'); laululavaFile.laululavaWorld(world); }
  raadiRoads(world.vectors);                    // Raadi park: the gravel cut-through the map lacks, gravel at the park road's mouth
  korveRoads(world.vectors);                    // road 210's fork and sweep where it meets the highway at Kõrveküla
  jakobiLaiVectors(world.vectors);              // road tones from Baeri through Jakobi to Lai
  raekodaVectors(world.vectors);                // the town hall square laid stone by stone
  janeseVectors(world.vectors);                // Jänese tänav has no painted lines
  arhitektiVectors(world.vectors);             // nor has Arhitekti by 24 to 28
  elvaVectors(world.vectors);                  // nor has Elva by 33 to 37, nor the lane by 35b
  katolikuVectors(world.vectors);              // nor has Veski from the Oru corner past the Catholic school
  uueturuVectors(world.vectors);                // no generated centre line through the Uueturu junction
  laiVectors(world.vectors);                    // the rebuilt Lai / Vabaduse junction paints its own ground
  pepleriVectors(world.vectors);                // Vanemuise after the Pepleri turn: cycle lane lines, no centre line
  keskusTeeVectors(world.vectors);              // Küüni by Kaubamaja is a pedestrian street: no lane lines
  riiaVectors(world.vectors);                   // Riia from Kalevi to Pepleri: a double centre line
  teatriparkVectors(world.vectors);             // the Vanemuine forecourt is paving, not a street
  kontserdimajaVectors(world.vectors);          // the park wall stops at the foot of the concert house's steps
  kuuniVectors(world.vectors);                  // Küüni beyond the first corner is a pedestrian street: no road lines
  if (TOOME_PREVIEW) bareEdges(world.vectors);  // a kerb is a measured stone there, none is painted (not by the laps)
  turuPaintVectors(world.vectors);              // Turu: the hatched island from Soola to Sadama, no centre lines on Sadama and the car park lanes
  road3PaintVectors(world.vectors);             // road 3 north of Kvissentali tee: two lanes, edge lines, the chevron island
  raadiStartVectors(world.vectors);             // Narva mnt beside the Raadi rally start: its lanes, hatching and turn lane, the path's line
  aoverePaintVectors(world.vectors);            // the Haava junction: the hatched band, gore and wedge on road 3
  ulenurmePaintVectors(world.vectors);          // road 2 at the Lennu interchange: lines by the median rail, the hatched wedge and gore
  narvaPaintVectors(world.vectors);             // Narva mnt from Jaama to Peetri: a double solid centre line
  ulikooliPaintVectors(world.vectors);          // Ülikooli, Jakobi, Rüütli, Küütri, Lossi: the old town has no centre lines
  lounaPaintVectors(world.vectors);             // Lõunakeskus to Sõinaste: no centre lines where the real roads have none, edge lines on the ring road
  kaluriVectors(world.vectors);                 // Kaluri lane and the car park behind McDonald's: bay lines only
  uueturuWalls(world.walls);                    // the office building on Uueturu in its real slate grey
  playtechWalls(world.walls);                   // SEB in dark brick, its neighbour white
  pootsmaniWalls(world.walls);                  // houses on Pootsmani in their own colours
  pootsmani12Walls(world.walls);                // and no. 12 on the east arm, built by hand
  raekodaWalls(world.walls);                    // Raekoja plats: its houses in their colours, the town hall by hand
  kuuniWalls(world.walls);                      // Küüni from the first corner to Raekoja plats: house colours (fronts painted in kuuni.js)
  kvissentaliWalls(world.walls);                // Kvissentali tee 10 and 12 are built by hand
  sireliWalls(world.walls);                     // so is Sireli 7a in Kõrveküla
  baeriStreetWalls(world.walls);                // upper Vallikraavi and Baeri
  valliStreetWalls(world.walls);                // the houses at the start of Vallikraavi in their colours
  coopWalls(world.walls);                       // and the Coop Konsum on Aruküla tee
  janeseWalls(world.walls);                     // and Jänese 1
  arhitektiWalls(world.walls);                  // Arhitekti 24, 26 and 28 are built by hand
  elvaWalls(world.walls);                       // and Elva 35b, 35c and 37
  vanemuiseWalls(world.walls);                  // and Vanemuise from Akadeemia to the theatre
  pepleriVanemuiseWalls(world.walls);           // and the lap's fronts from Tiigi down Pepleri and up Vanemuise to Akadeemia
  laululavaFile?.laululavaWalls(world.walls);   // the song festival grounds: the map's closed blocks go
  kontserdimajaWalls(world.walls);              // the concert house's front block over the terrace is built by hand
  korveWalls(world.walls);                      // and Kõrveküla's south approach (Rähni, road 210, the centre)
  korve2Walls(world.walls);                     // and Kõrveküla's school, Kooli tn and the Hariduse tn corner
  riiaWalls(world.walls);                       // and Riia tänav from Küüni towards Pepleri
  korve3Walls(world.walls);                     // and the Kubjaringi green and Hariduse tn by the pond
  korve4Walls(world.walls);                     // and the old Hariduse tn row east of the pond, Pärna 33
  haridus10Walls(world.walls);                  // and Hariduse 10 by the pond, built by hand
  katolikuWalls(world.walls);                   // and the Catholic school on Oru, with its yard
  katoliku2Walls(world.walls);                  // and the Catholic church opposite it and the villa at Veski 5
  veskiFrontsWalls(world.walls);                // Veski's house fronts along the lap, Oru to Kuperjanovi
  noelaWalls(world.walls);                      // and the farms along the village road in Nõela
  raadiWalls(world.walls);                      // and Foxway and the terraces at the west end of Keskuse tee, Raadi
  raadi2Walls(world.walls);                     // and the east end of Keskuse tee with the Mõisapiiri houses
  raadi3Walls(world.walls);                     // and the west end of Mõisapiiri and the Mõisahärra loop
  raadi4Walls(world.walls);                     // and the shops round the route 95 roundabout at Raadi
  lounakeskusWalls(world.walls);                // Lõunakeskus, Hotel Sophia and Teaduspark
  lounakeskus2Walls(world.walls);               // Bauhof, Circle K, McDonald's, KFC, Lidl and Optika
  lounakeskus3Walls(world.walls);               // Alexela, Decora, Stokker, Spektri, Aardla, Olerex
  lounakeskus4Walls(world.walls);               // K-Rauta, the Riia 140 yard, Selver Teemandi, Tammetõru
  lounakeskus5Walls(world.walls);               // the Riia road houses, Riia 128 to Sõinaste
  turuWalls(world.walls);                       // Turu tänav: Swedbank, Circle K, McDonald's, Turu 3 to 7
  turu2Walls(world.walls);                      // Soola and Kaluri: Kaluri 2, Hotell Tartu, the glass office
  turu3Walls(world.walls);                      // AHHAA, the Turu 8 halls, Tigutorn, Väike-Turu 3
  turu4Walls(world.walls);                      // Aura, Zeppelin, Turu 9 and 11
  ulikooliWalls(world.walls);                   // Ülikooli by the town hall: the von Bock house, Werner, Draakon, Lossi 3
  ulikooli2Walls(world.walls);                  // the university's main building and the houses opposite
  ulikooli3Walls(world.walls);                  // Ülikooli kohvik, the old church, Jakobi 4, Munga
  ulikooli4Walls(world.walls);                  // Rüütli from Gildi to the square, Küütri, the Gildi corners
  ulikooli5Walls(world.walls);                  // Ülikooli from the town hall to Poe, Lossi up to Inglisild
  narvaWalls(world.walls);                      // Narva mnt by Võidu sild: Spark Hub, the Fortuuna tower, Narva 9
  narva7Walls(world.walls);                     // Narva mnt from Peetri kirik to Raadi Maxima
  aovereWalls(world.walls);                     // the three houses on Aasa tee by the Haava junction
  aovere3Walls(world.walls);                    // the farms round the Haava junction: Alrey, Kiigi tee, the end of Aasa tee
  aovere2Walls(world.walls);                    // the Haava junction: Olerex's shop (its canopy is built by hand)
  rehetareWalls(world.walls);                   // Soinaste: Rehetare tee 1 (built by hand) and the halls on Rehepapi tee
  rattasepaWalls(world.walls);                  // Soinaste: Rattasepa tee 5 (built by hand) and the strip at Rehepapi tee 4
  narva6Walls(world.walls);                     // Narva mnt 86 to 149: the boarded and plastered houses up towards Peetri
  narva5Walls(world.walls);                     // Narva mnt 84 to 107: the student house, the Jüri church, the boarded houses
  narva4Walls(world.walls);                     // Ujula: the Coop Konsum block and the university sports hall
  narva3Walls(world.walls);                     // Narva mnt 27 to 69: the dormitory, Lemon Gym, Neste, the salmon house
  narva2Walls(world.walls);                     // Narva mnt at Kivi: Linnamuuseum, Circle K, Coop, the cat dormitory, Selver
  turu5Walls(world.walls);                      // Turu south to the Sõpruse bridge
  turu6Walls(world.walls);                      // Aleksandri 8-12, Dorpat hotel
  astelpajuWalls(world.walls);                  // Mööbliait, Circle K and the corner house by road 3
  laiFrontsWalls(world.walls);                  // Jakobi and Lai fronts along the lap
  laiGap(world);                                // the passage by Lai 30 into its yard, widened and freed
  kvissentali2Walls(world.walls);               // Kvissentali tee from Lootsi to road 3
  arukulaWalls(world.walls);                    // road 3 at Aruküla tee: Salvest, flats, Olerex
  ulenurmeKonsumWalls(world.walls);             // Ülenurme Konsum and the red house beside it
  lennuakadeemiaWalls(world.walls);             // Lennuakadeemia and Lennu 42
  ermWalls(world.walls);                       // the Estonian National Museum and the distillery ruin
  kaupmeheWalls(world.walls);                  // the Kaupmehe flats and the Coop by road 95
  raadiManorWalls(world.walls);                // the Raadi manor's gatehouse, water tower and white house
  vaksaliWalls(world.walls);                   // Tartu railway station, its platforms and the water tower
  lennujaamWalls(world.walls);                  // Tartu Airport: the terminal, the tower, the hangars
  riia2Walls(world.walls);                      // Riia tänav: Riia Kvartal, Riia 24, Pauluse church
  riia3Walls(world.walls);                      // Riia tänav: Aparaaditehas, Hektor, the railway bridge
  riia4Walls(world.walls);                      // Riia tänav: Lembitu to Väike kaar, Oskar Luts's house
  riia5Walls(world.walls);                      // Riia tänav: Väike kaar to Suur kaar, Selver ABC
  riia6Walls(world.walls);                      // Riia tänav: Suur kaar to the Ravila lights
  ravilaWalls(world.walls);                     // Ravila tänav: Riia to Nooruse
  ravila2Walls(world.walls);                    // Ravila tänav: the campus, Nooruse to Tulika
  ravila3Walls(world.walls);                    // Ravila tänav: Tulika to Viljandi mnt, the Coop
  angerjaWalls(world.walls);                    // Äksi, Angerja tänav: the houses round the jogger's loop in their colours
  jaaaegWalls(world.walls);                     // the Ice Age Centre in Äksi is built by hand, its neighbours get their colours
  mandelWalls(world.walls);                     // Mandel kohvik at Veski 7: white render
  veskiEndWalls(world.walls);                   // the white house and the brick block at the end of Veski
  keskusWalls(world.walls);                     // Kvartal, Tasku and the market hall in their colours
  kroonuaiaWalls(world.walls);                  // Kroonuaia and the Jakobi hill: every house in its own colours
  jakobiLaiWalls(world.walls);                  // house colours along Jakobi and Lai
  oridentWalls(world.walls);                    // the Orident house on the Baeri/Jakobi corner is built by hand
  deltaWalls(world.walls);                      // the Delta centre across the river from Lai is built by hand
  mallsWalls(world.vectors);                    // the shopping centres one drives into stand in for the survey's houses (src/world/tartu/malls.js)
  kuperjanovi2Walls(world.walls);               // Kuperjanovi from Veski to Vallikraavi: painted fronts
  kuperjanoviWalls(world.walls);                // the white house on the Kuperjanovi corner is built by hand
  pepleriWalls(world.walls);                    // Pepleri: the church is built by hand, the blocks get their colours
  if (VANAMOISA) vanamoisaWorld(world);         // the road circuit of 1959 over today's roads and fields (src/world/tartu/vanamoisa.js)
  if (TOOME_PREVIEW) tartuPlacesWorld(world);            // the sights made in Blender: the cathedral ruins, the town hall ... (src/world/tartu/places.js)
  if (ronguMarks) ronguMarks.ronguWorld(world);          // Rõngu: its church is Blender's, the castle ruin and the song stage stop a car (src/world/rongu/marks.js)
  } else if (RIGA) { rigaWorld(world);             // Riga (src/world/riga/world.js)
  } else if (HEL) { helsinkiWorld(world); if (VANTAA) vantaaWorld(world);          // Helsinki (src/world/hel/world.js)
  } else if (HML) { ahvenistoWorld(world); hmlPlacesWorld(world);      // Ahvenisto: the tarmac's exact edge, the rails and the pit wall (src/world/hml/ahvenisto.js)
  } else if (RAPLA) { raplaWorld(world); smWorld(world); raplaTownWorld(world);         // Rapla: no filled-in woods on the kart track's grass (src/world/rpl/kart.js)
  } else if (PARNU) { beachWalls(world.walls); mudWalls(world.walls); oldTownWalls(world.walls); centreWalls(world.walls); riverWalls(world.walls); ruutliWalls(world.walls); akadeemiaWalls(world.walls); kuningaWalls(world.walls); lounaWalls(world.walls); nikolaiWalls(world.walls); lounaEastWalls(world.walls); supeluseWalls(world.walls); tammsaareWorld(world); puhavaimuWalls(world.walls); prnRaekodaWalls(world.walls); ruutliEastWalls(world.walls); portArturWalls(world.walls); prnLaiWalls(world.walls); placesWalls(world.walls); sildDeck(world.decks); raamaWalls(world.walls); raamaDeck(world.decks); papiniiduDeck(world.decks); papiniiduVectors(world.vectors); haiglaWalls(world.walls); places2Walls(world.walls); audruPitsWalls(world.walls); rxVectors(world.vectors); audruLaneVectors(world.vectors); rxWorld(world); riiaMntWorld(world); papsaareWorld(world); if (PRN_PREVIEW) prnMarksWorld(world);     // Pärnu (the rallycross's gravel and tyres: src/world/prn/rallycross.js): the beach's landmarks in their own colours (src/world/prn/beach.js)
  } else { lukatiDeck(world.decks); nommeDeck(world.decks); nommeWalls(world.walls); piritaVectors(world.vectors); const [cLines, tmData, pfGot] = await Promise.all([centreLines(), tmLoad(DATA), pfLoad(DATA), stoneWallsReady()]); pfData = pfGot; centreVectors(world.vectors, cLines); setOldTown(inOldTown); setTownLooks(LANDMARKS); setFacades(centreFacades, facadeIn); world.addBushes(centreBushes()); piritaKeskusWalls(world.walls); piritaSildWorld(world); piritaSildWalls(world.walls); raeplatsWalls(world.walls); gatesWalls(world.walls); toompeaWalls(world.walls); castleWalls(world.walls); kiekWalls(world.walls); toomkirikWalls(world.walls); margareetaWalls(world.walls); kadripalaceWalls(world.walls); kadriVectors(world.vectors); kumuWalls(world.walls); lennusadamWalls(world.walls); patareiWalls(world.walls); noblessnerWalls(world.walls); noblessnerFrontWalls(world.walls); velodroomWalls(world.walls); selverWalls(world.walls); peetriSouthWalls(world.walls); peetriEastWalls(world.walls); peetriNorthWalls(world.walls); peetriSelverWalls(world.walls); fahleWalls(world.walls); lauluvaljakWalls(world.walls); teletornWalls(world.walls); piritaKloosterWalls(world.walls); linnahallWalls(world.walls); aroundWalls(world.walls); roccaWalls(world.walls); olevisteWalls(world.walls); nigulisteWalls(world.walls); peetriKopliWalls(world.walls); laikeWalls(world.walls); airportWalls(world.walls); fkVectors(world.vectors); fkWalls(world.walls); rkVectors(world.vectors); rkWalls(world.walls); ukVectors(world.vectors); ukWalls(world.walls); hbWalls(world.walls); krVectors(world.vectors); krWalls(world.walls); lpVectors(world.vectors); fyVectors(world.vectors); ptVectors(world.vectors); pfVectors(world.vectors, pfData); tmVectors(world.vectors, tmData); tpVectors(world.vectors); pkVectors(world.vectors); pyVectors(world.vectors); kdVectors(world.vectors); kdWalls(world.walls); peetriRowWalls(world.walls); lgWalls(world.walls); klVectors(world.vectors); klWalls(world.walls); t1Walls(world.walls); estoniaPstWalls(world.walls); ravalaWalls(world.walls); kangaWalls(world.walls); liivalaiaWalls(world.walls); remasterWalls(world.walls); }   // Tallinn: the lap's own tarmac, lines and sandy verges (src/world/tln/pirita.js); Tartu maantee's medians, islands and footways (tartumnt.js); the centre's lines as measured on the air photo, none on its stone streets (centre.js)
  roadWearWorld?.(world);
  if (DRIVE_IN) hallsWorld?.();                    // the sights one drives into, where they stand in for the survey's houses (src/world/<city>/halls.js)
  if (TAPA) tapaWorld(world);                      // Tapa's autocross: no trees on its course (src/world/tln/tapacross.js)
  if (PLANTED.length) world.addBushes(PLANTED);    // hand-laid hedges and shrub beds as the map's leafy lumps (src/world/plantings.js)
  quality.coarseStep = coarseStep();
  if (tightPhone || params.has('tilepad')) quality.tilePad = +params.get('tilepad') || 120;   // (see tightRest)
  quality.packedOverview = !shrinker;               // (the far ground's overview packed on a computer; a phone shrinks its JPG)
  quality.farHalf = smallPhone && !!HAZE;
  terrain = createTerrain(world, renderer, quality);
  scene.add(terrain.group);
  barTo(70, 80, 4);
  await new Promise((r) => setTimeout(r));
  await Promise.race([adsReady, new Promise((r) => setTimeout(r, 3000))]);   // the TOREPOOD poster, before the advert atlas is painted
  await stopsReady;
  tartuKerbs = TOWN_PREVIEW && walksReady ? createWalks(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, keep: TOOME_HOLD ? byLapKept : null }) : null;      // Tartu's centre and Karlova, Pärnu's town: measured kerbs and pavements, before anything stands on the ground (tools/tartu/walks.py)
  if (tartuKerbs) await tartuKerbs.load(walksReady);
  const buildBuildings = HML ? (await import('./world/hml/houses.js')).createHouses(world, world.meta.height) : TOWN_PREVIEW && params.get('houses') !== '0' ? (await import('./world/tartu/houses.js')).createTartuHouses(world, createBuildings(world.walls, world.meta.height), sendTex) : createBuildings(world.walls, world.meta.height);   // (Hämeenlinna: real roofs and Finnish houses, tools/fin/houses.py; Tartu's centre and Karlova under ?fin=1, tools/tartu/houses.py)
  if (buildBuildings.probe && !isTouch) addKindProbe(buildBuildings.probe());
  askFrontRooms(world);                                    // (the rooms behind the windows of the houses made by hand: src/world/frontrooms.js)
  if (NEW_TREES) await parts[CITY].treesBy(+params.get('treesby') || 20000);
  const buildTrees = createTrees(quality, renderer, world, RAYS_ANEW ? (trees) => parts[CITY].shadePainted(renderer, trees, { small: isTouch || !!xlow, sun: lights.sunOffset }) : null);
  if (buildTrees.near) scene.add(buildTrees.near);
  const buildLow = createLowObjects(world, quality);
  const buildMarks = createRoadMarkings(world);
  const rplWalls = RPL_PREVIEW ? (await import('./world/rpl/marks.js')).churchyardWall(world.vectors.walls || []) : null;
  if (rplWalls) await stoneWallsReady();
  const buildWalls = createWalls(world, TALLINN ? (a) => oldRampWall(a) || kadriWallHide(a) || lauluWallHide(a) || vabaWallHide(a) : TOOME_PREVIEW ? (await import('./world/tartu/landmarks.js')).vaneWallHide : null, RPL_PREVIEW ? (s) => s.sx > -1 && s.sz < 3 : null, rplWalls || undefined);      // (Rapla's by its two laps stay plain)
  trackside = hand(createTrackside)(world, scene);       // before any sector loads: it adds a kerb to the ground
  trackKerbs = hand(createTrackKerbs)(world, scene);     // the 10 cm kerbs of the pavements along the lap (before any sector loads too)
  // the hand-placed props of the hand-made places (worked out once: the clear hook keeps lights and poles round them)
  let handPlaced = null;
  const handExtras = () => (handPlaced ||= !TARTU ? [] : [...extraProps(), ...aksiProps(), ...pootsmaniProps(), ...kvissentaliProps(), ...mandelProps(), ...veskiEndProps(), ...coopProps(), ...jaaaegProps(), ...valliStreetProps(), ...keskusProps(), ...kroonuaiaProps(), ...baeriStreetProps(), ...pepleriProps(), ...kuuniProps(), ...arhitektiProps(), ...haridus10Props(), ...kaluriProps(), ...ulikooliProps(), ...ulikooli2Props(), ...ulikooli3Props(), ...raadiParkProps(), ...raadiStartProps()]);
  // where crowded lights and poles are not thinned: round hand-placed props, bus stops and hand-painted ground
  const keepOutCircles = (hand) => [
    ...hand.map(([, x, z]) => ({ x, z, r: 60 })),
    ...STOPS.map((st) => ({ x: st.x, z: st.z, r: 20 })),
    ...(world.vectors.overPaint || []).map((a) => {
      let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
      for (const [x, z] of a.outer) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      return { x: (x0 + x1) / 2, z: (z0 + z1) / 2, r: Math.hypot(x1 - x0, z1 - z0) / 2 + 40 };
    }),
  ];
  const parnuClear = (d) => {
    const out = sildClear(d);                     // Kesklinna sild's own lamps and rails are built by hand (src/world/prn/kesklinnasild.js)
    if (PRN_PREVIEW) for (const id of mudClear(d)) out.add(id);   // (the preview's garden has its own lamps and benches)
    for (const id of sandClear(d)) out.add(id);   // the beach's lifeguard tower and a booth (src/world/prn/beach.js)
    // (and what stands where a bus shelter now is, as in Tartu and Tallinn: 37 lamps, boxes, benches and signs, 9 Dec 2026)
    if (withStops) for (const id of busStopClear(d)) out.add(id);
    return out;
  };
  const raplaClear = (d) => {
    const out = raplaRoadClear(d);                // Viljandi mnt's crossings have their measured zebras (src/world/rpl/roads.js)
    if (RPL_PREVIEW) for (const id of ['-4_4:351', '-4_4:210', '-4_4:272']) out.add(id);      // (a pole, a sign and a second lamp the survey put on the central square)
    if (withStops) for (const id of busStopClear(d)) out.add(id);
    return out;
  };
  const attachProps = props = createProps(world, { scene, shadows: !isTouch, heads: (LIGHT_LOOK && LOWLIGHT) || !!wetStreaks || !!lampLight || (!!carLights && !!parts[CITY].CAR_BEAMS), lampLight: !!lampLight, forms: TOWN_PREVIEW ? scene : null, plainOnly: TLN_PREVIEW && !LAP_BLEND ? (x, z) => !!lapBeside(x, z) : RPL_PREVIEW ? (x, z) => Math.hypot(x - 40, z + 40) < 320 : null, city: TARTU ? '' : CITY, drape: HML, poolLight: HML ? 0.4 : 0, skipOwn: TALLINN ? (x, z) => (withStops && busStopHolds(x, z)) || peetriKopliSkip(x, z) : ronguMarks ? ronguMarks.ronguSkip : null, clear: !TARTU ? (d) => (TALLINN ? new Set([...raeplatsClear(d), ...kadriClear(d), ...vabaClear(d), ...airportClear(d), ...lennusadamClear(d), ...patareiClear(d), ...iglaClear(d), ...noblessnerClear(d), ...tmsClear(d), ...tpClear(d), ...fyClear(d), ...(DRIVE_IN && hallsClear ? hallsClear(d) : []), ...(withStops ? busStopClear(d) : [])]) : new Set([...(PARNU ? parnuClear(d) : RAPLA ? raplaClear(d) : []), ...((DRIVE_IN && hallsClear?.(d)) || [])])) : (d) => { const out = clearProps(d); for (const id of coopClear(d)) out.add(id); for (const id of mallsClear()) out.add(id); for (const id of kroonuaiaClear(d)) out.add(id); for (const id of kaluriClear(d)) out.add(id); for (const id of riia3Clear(d)) out.add(id); for (const id of ravilaClear(d)) out.add(id); for (const id of ulikooliClear(d)) out.add(id); for (const id of narvaClear(d)) out.add(id); for (const id of raadiClear(d)) out.add(id); for (const id of raadiStartClear(d)) out.add(id); for (const id of aovereClear(d)) out.add(id); for (const id of winbaumClear(d)) out.add(id); if (params.get('thin') !== 'off') { propThin = thinProps(d, world.vectors, handZones(keepOutCircles(handExtras())), out); for (const id of propThin.cleared) out.add(id); } if (withStops) for (const id of busStopClear(d)) out.add(id); return out; }, extra: () => [...handExtras(), ...(withStops ? busStopProps() : []), ...(TALLINN ? [...piritaPropsFor(world.vectors), ...ptProps(), ...pfProps(pfData), ...pkProps(), ...castleProps(), ...peetriKopliProps(), ...tmsProps(), ...tpProps()] : RAPLA ? raplaRoadProps() : [])] });
  if (TARTU) {
  mandelSignSkip(world);                        // Mandel's name is painted on its wall, not a box sign
  coopSignSkip(world);                          // the Coop's letters are built on its walls
  ulikooliSignSkip(world);                      // Werner's name is painted on its own front
  arukulaSignSkip(world);                       // the factory shop's boards are painted on its wall
  kaupmeheSignSkip(world);                      // the Coop's name is painted on its wall
  turu4SignSkip(world);                         // Zeppelin's and Aura's letters are painted on their walls
  kuuniSigns(world);                            // the taproom's box sign on two more sides of its kiosk
  }
  laululava = laululavaFile ? laululavaFile.createLaululava(scene, world, { shadows: !isTouch, touch: isTouch }) : null;
  tartuMarks = TOOME_PREVIEW || ronguMarks ? await import('./world/tartu/landmarks.js').then((m) => m.createLandmarks(scene, world, { shadows: !isTouch, places: [...(TOOME_PREVIEW ? m.PLACES : []), ...(ronguMarks?.MARKS || [])] })) : RPL_PREVIEW ? (await import('./world/tartu/landmarks.js')).createLandmarks(scene, world, { shadows: !isTouch, places: (await import('./world/rpl/marks.js')).MARKS, dir: 'rpl' }) : null;      // the lap's landmarks as Blender made them, before the map's signs and the houses' parts, whose places they take (src/world/tartu/landmarks.js)
  const attachSigns = createSigns(world);
  if (ATTACHED && JOIN[ATTACHED] && params.get('portal') !== '0') portal = (await import('./world/portal.js')).createPortal(scene, world, { ...JOIN[ATTACHED], phone: isTouch, shadows: !isTouch, through: (v) => audio.portal?.(v) });
  if (ATTACHED === 'tapa') tapaRails = (await import('./world/tapa/rails.js')).createRails(scene, world, { phone: isTouch || !!xlow, shadows: !isTouch });      // Tapa's tracks and yard
  fuel = createFuelStations(scene, world, { tallinn: !TARTU, shadows: !isTouch, busy: () => !!(race?.running || raceMode?.ghost || raceMode?.pin || stage?.running || velo?.running), held: () => piritaLapping() });   // (the stations by the Pirita lap)   // every fuel station in its brand's look: canopy, pumps, pylon, shop band (src/world/fuel.js)
  stores = createStores(scene, world, { tallinn: !TARTU, shadows: !isTouch, busy: () => !!(race?.running || raceMode?.ghost || raceMode?.pin || stage?.running || velo?.running), held: () => piritaLapping() });   // every Selver and Coop store without a front of its own in its brand's look (src/world/stores.js)
  janese = hand(createJanese)(scene, world, { shadows: !isTouch, view: isTouch ? 240 : 520 });
  aksi = hand(createAksi)(scene, world, { shadows: !isTouch });
  karkna = hand(createKarkna)(scene, world, { shadows: !isTouch, view: isTouch ? 200 : 300 });    // the two boys by the Kärkna flats
  parked = createParked(scene, world, { shadows: !isTouch, touch: lite, plain: EARLY > 0, calm: smallPhone ? 11 : 0, camera });         // (Tallinn's own cars since 30 Nov 2026: src/world/tln/parkedtln.js)
  parked.detail = gfx.levels[gfx.level]?.fx ?? 1;
  if (withStops) busStops = createBusStops(scene, world, { shadows: !isTouch, plainOnly: TLN_PREVIEW && !LAP_BLEND ? (x, z) => !!lapBeside(x, z) : null, keep: () => !!piritaHold() });   // (by the Pirita-Kose lap as they were; what a lap brings stays while lapping)
  pootsmani = hand(createPootsmani)(scene, world, { shadows: !isTouch });
  pootsmani12 = hand(createPootsmani12)(scene, world, { shadows: !isTouch });
  angerja = hand(createAngerja)(scene, world, { shadows: !isTouch });
  raekoda = hand(createRaekoda)(scene, world, { shadows: !isTouch });
  kuuni = hand(createKuuni)(scene, world, { shadows: !isTouch });
  kuuni.holo.bindClicks(camera, canvas);         // the Anderson's hologram opens the taproom's site
  busStops?.bindClicks(camera, canvas, () => (mode === 'drive' ? car : null));   // the TOREPOOD poster opens the shop (after the hologram: its hover clears the hand)
  kuperjanovi = hand(createKuperjanovi)(scene, world, { shadows: !isTouch });
  pepleri = hand(createPepleri)(scene, world, { shadows: !isTouch });
  kaubamaja = hand(createKaubamaja)(scene, world, { shadows: !isTouch });
  winbaum = hand(createWinbaum)(scene, world, { shadows: !isTouch });        // the Winbaum cabin advert by LAP START (?winbaum=0 hides it)
  winbaum.bindClicks(camera, canvas, () => (mode === 'drive' ? car : null));   // tapping the cabin or its sign opens winbaum.ee (after the posters: hover)
  keskus = hand(createKeskus)(scene, world, { shadows: !isTouch });
  adViews = TARTU ? createAdViews({ winbaum, holo: kuuni.holo, posters: extraPosters, drag: () => drag }) : PARNU ? createAdViews({ audru: () => audruPlace }) : HEL ? createAdViews({ thunder: () => thunder }) : null;   // how often the adverts are seen and tapped, for /ads (src/adviews.js)
  keskusTee = hand(createKeskusTee)(scene, world, { shadows: !isTouch });
  orident = hand(createOrident)(scene, world, { shadows: !isTouch });
  delta = hand(createDelta)(scene, world, { shadows: !isTouch });
  malls = hand(createMalls)(scene, world, { shadows: !isTouch, touch: isTouch, wade: wadeSplash, busy: hallsWait, others: () => mp?.bodies() || [] });
  vabadusLights = hand(createVabadusLights)(scene);
  kvissentali = hand(createKvissentaliTee)(scene, world, { shadows: !isTouch });
  sireli = hand(createSireli)(scene, world, { shadows: !isTouch });
  coop = hand(createCoop)(scene, world, { shadows: !isTouch });
  jaaaeg = hand(createJaaaeg)(scene, world, { shadows: !isTouch });
  discgolf = hand(createDiscGolf)(scene, world, audio, { shadows: !isTouch });
  janeseMaja = hand(createJaneseMaja)(scene, world, { shadows: !isTouch });
  arhitekti = hand(createArhitekti)(scene, world, { shadows: !isTouch });
  elva = hand(createElva)(scene, world, { shadows: !isTouch });
  vanemuise = hand(createVanemuise)(scene, world, { shadows: !isTouch });
  pepVan = hand(createPepleriVanemuise)(scene, world, { shadows: !isTouch });
  korve = hand(createKorvekula)(scene, world, { shadows: !isTouch });
  korve2 = hand(createKorvekula2)(scene, world, { shadows: !isTouch });
  riia = hand(createRiia)(scene, world, { shadows: !isTouch });
  teatri = hand(createTeatripark)(scene, world, { shadows: !isTouch });
  kontserdimaja = hand(createKontserdimaja)(scene, world, { shadows: !isTouch });
  korve3 = hand(createKorvekula3)(scene, world, { shadows: !isTouch });
  korve4 = hand(createKorvekula4)(scene, world, { shadows: !isTouch });
  pirita = TALLINN ? createPirita(scene, world, { shadows: !isTouch, wood: (kind, level) => audio.wood?.(kind, level), keep: piritaLapping }) : null;     // the lap's patches, rails and gutter as the car comes
  if (TALLINN && TLN_PREVIEW) tramTreeMoves(world);                             // (street trees a tram would drive through: src/world/tln/treemoves.js)
  toomeLine = TARTU ? createToomeLine(scene, world, { keep: piritaLapping }) : null;                       // Toomemägi's racing line worn darker, a few skid marks (src/race/toomeline.js)
  centreMarks = TALLINN ? createCentreMarks(scene, world, { rails: !TLN_PREVIEW || params.get('rails') === '0' }) : null;               // the centre's worn tarmac, lids, grates and tram rails (src/world/tln/centremarks.js)
  cityWalls = TALLINN ? createCityWalls(scene, world, buildBuildings.material) : null;     // the Old Town's walls between the map's towers
  roadWear = createRoadWear ? createRoadWear(scene, world, { phone: isTouch || !!xlow, sun: lights.sunOffset, send: sendTex, keep: () => !!piritaHold(), sound: (kind, level) => audio.rubber?.(kind, level) }) : null;      // wheel tracks, stopping zones, cracks and broken edges of the new cities' streets (src/world/roadwear.js)
  pave = TALLINN || BORN_NEW ? createPave(scene, world, { phone: isTouch, shadows: !isTouch, stride: quality.terrainStride, keep: () => !!piritaHold() }) : null;     // the pavements and kerbs of the city's base map (src/world/tln/pave.js)
  crownStreets(world);                                       // a few old streets of stone stand higher in their middle (src/world/crown.js)
  settFeelStart(world);
  driveIns = DRIVE_IN && createHalls ? createHalls(scene, world, { shadows: !isTouch, touch: isTouch, wade: wadeSplash, busy: hallsWait }) : null;
  // (a phone short of memory has the sights that its haze lets it see, and a street more; none is let go on a lap)
  const sights = { shadows: !isTouch, near: tightPhone ? () => hazeEnd + 300 : null, keep: hallsWait };
  remaster = BORN_NEW ? createMarks(scene, world, { ...sights, stride: quality.terrainStride }) : HML ? createHmlPlaces(scene, world, sights) : TALLINN || RPL_PREVIEW ? createRemaster(scene, world, sights) : TOOME_PREVIEW ? createTartuPlaces(scene, world, sights) : PRN_PREVIEW ? createPrnMarks(scene, world, sights) : null;     // the places and streets made in Blender (src/world/tln/remaster.js; Helsinki's and Riga's: src/world/{hel,riga}/marks.js, Hämeenlinna's: src/world/hml/places.js)
  raeplats = TALLINN ? createRaeplats(scene, world, { shadows: !isTouch }) : null;     // the town hall's front and tower, the Christmas market (src/world/tln/raeplats.js)
  gates = TALLINN ? createGates(scene, world, { shadows: !isTouch }) : null;           // Viru gate's towers (src/world/tln/gates.js)
  toompea = TALLINN ? createToompea(scene, world, { shadows: !isTouch }) : null;       // Nevski cathedral (src/world/tln/toompea.js)
  castle = TALLINN ? createCastle(scene, world, { shadows: !isTouch }) : null;         // Toompea castle's pink front, Pikk Hermann (src/world/tln/castle.js)
  kiek = TALLINN ? createKiek(scene, world, { shadows: !isTouch }) : null;             // Kiek in de Kök (src/world/tln/kiek.js)
  toomkirik = TALLINN ? createToomkirik(scene, world, { shadows: !isTouch }) : null;   // Toomkirik's tower (src/world/tln/toomkirik.js)
  margareeta = TALLINN ? createMargareeta(scene, world, { shadows: !isTouch }) : null; // Paks Margareeta and the Great Coastal Gate (src/world/tln/margareeta.js)
  kadriorg = TALLINN ? createKadriorg(scene, world, { shadows: !isTouch, touch: isTouch, water: (geo, y) => { const m = water.addPiece(geo, y); waterMirror?.watch([m]); return m; } }) : null;       // Kadriorg palace's flower garden: beds, fountains, pools, the terrace wall and grotto (src/world/tln/kadriorg.js)
  kadripalace = TALLINN ? createKadripalace(scene, world, { shadows: !isTouch, touch: isTouch }) : null; // the palace itself, its pavilions and forecourt by hand (src/world/tln/kadripalace.js)
  kumu = TALLINN ? createKumu(scene, world, { shadows: !isTouch }) : null;             // Kumu: the green glass wedge, the arc wing, skylight bars and ramps (src/world/tln/kumu.js)
  velodroom = TALLINN ? createVelodroom(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null; // the Pirita velodrome and the kiosk shelter at the lap's start (src/world/tln/velodroom.js)
  noblessnerFronts = TALLINN ? createNoblessnerFronts(scene, world, { shadows: !isTouch }) : null; // Noblessner's new blocks: the terraced blocks on the promenade, the striped corner block, the courtyard block (src/world/tln/noblessnerfronts.js)
  marinas = TALLINN ? createMarinas(scene, world, { shadows: !isTouch }) : null; // Noblessner's and the Seaplane Harbour's pontoons, yachts and motor boats (src/world/tln/marinas.js)
  noblessner = TALLINN ? createNoblessner(scene, world, { shadows: !isTouch }) : null; // Noblessner: Valukoda and Kai in brick, the painted quay numbers and NOBLESSNER, red crane lamps, planters, café tables, the propeller (src/world/tln/noblessner.js)
  iglupark = TALLINN ? createIglupark(scene, world, { shadows: !isTouch }) : null; // Noblessner's Iglupark: sauna pods on the quay, the crane runway with its bulb strings, the blue gantry, pavilions and sails (src/world/tln/iglupark.js)
  patarei = TALLINN ? createPatarei(scene, world, { shadows: !isTouch }) : null; // Patarei sea fortress: limestone walls with brick-framed windows over the map's model, tin roofs, the MEREKINDLUS chimney (src/world/tln/patarei.js)
  lennusadam = TALLINN ? createLennusadam(scene, world, { shadows: !isTouch }) : null; // Lennusadam: the hangar (concrete, glazing, towers, entrance block, lanterns), the ringed square, flags, playground, buoys, five museum ships on land, Suur Tõll at the quay (src/world/tln/lennusadam.js)
  vabaduse = TALLINN ? createVabaduse(scene, world, { shadows: !isTouch }) : null; // Vabaduse väljak: the Victory Column, its terrace and pits, the square (src/world/tln/vabaduseblend.js)
  lauluvaljak = TALLINN ? createLauluvaljak(scene, world, { shadows: !isTouch }) : null; // the song festival arch, its tiers and the fire tower (src/world/tln/lauluvaljak.js)
  teletorn = TALLINN ? createTeletorn(scene, world, { shadows: !isTouch, note: (t, ms) => hud.note(t, ms), busy: () => !!(race?.running || raceMode?.ghost || raceMode?.pin || stage?.running || velo?.running),
    onLap: (t) => { towerLap?.lap(t, car); stats.short('tower', 'finish', carId); }, onLapStart: () => { towerLap?.started(); stats.short('tower', 'start'); },
    record: () => { let m = 0; for (const r of mp.towerLaps || []) if (r.ms > 0 && (!m || r.ms < m)) m = r.ms; return m / 1000; } }) : null; // the TV tower: podium, shaft, pod and mast, and its car lift (src/world/tln/teletorn.js, teletornlift.js)
  // Helsinki's: the lift up the Olympic Stadium's tower and the jump off it (src/world/hel/stadiontower.js)
  stadiumTower = HEL && HEL_PREVIEW ? createStadiumTower(scene, world, { shadows: !isTouch, note: (t, ms) => hud.note(t, ms), busy: () => !!(race?.running || raceMode?.ghost || raceMode?.pin) }) : null;
  tower = teletorn || stadiumTower;
  piritaKlooster = TALLINN ? createPiritaKlooster(scene, world, { shadows: !isTouch, busy: () => !!velo?.running }) : null; // the Pirita convent ruin (src/world/tln/piritaklooster.js)
  linnahall = TALLINN ? createLinnahall(scene, world, { shadows: !isTouch }) : null; // Linnahall by the sea (src/world/tln/linnahall.js)
  rocca = TALLINN ? createRocca(scene, world, { shadows: !isTouch }) : null; // the open-air museum at Rocca al Mare (src/world/tln/rocca.js)
  oleviste = TALLINN ? createOleviste(scene, world, { shadows: !isTouch }) : null; // Oleviste's spire (src/world/tln/oleviste.js)
  niguliste = TALLINN ? createNiguliste(scene, world, { shadows: !isTouch }) : null; // Niguliste's helm (src/world/tln/niguliste.js)
  peetriKopli = TALLINN ? createPeetriKopli(scene, world, { shadows: !isTouch }) : null;     // Kopli tee in Peetri, nos. 56 and 58 (src/world/tln/peetrikopli.js)
  roccaKeskus = TALLINN ? createRoccaKeskus(scene, world, { shadows: !isTouch }) : null;   // the car park of Rocca al Mare keskus and the mall's front (src/world/tln/roccakeskus.js)
  ulemisteKeskus = TALLINN ? createUlemisteKeskus(scene, world, { shadows: !isTouch }) : null;   // the west car park of Ülemiste keskus and the mall's front (src/world/tln/ulemistekeskus.js)
  ulemisteT1 = TALLINN ? createUlemisteT1(scene, world, { shadows: !isTouch }) : null;   // Ülemiste keskus' north corner, T1 with its wheel and Ülemiste station (src/world/tln/ulemistet1.js)
  haabersti = TALLINN ? createHaabersti(scene, world, { shadows: !isTouch }) : null;   // Unibet Arena, Circle K, Rocca al Mare's east end, McDonald's and the Audi tower (src/world/tln/haabersti.js)
  kristiineKeskus = TALLINN ? createKristiineKeskus(scene, world, { shadows: !isTouch }) : null;   // the car parks of Kristiine keskus and the mall's two fronts (src/world/tln/kristiinekeskus.js)
  linnahallPark = TALLINN ? createLinnahallPark(scene, world, { shadows: !isTouch }) : null;   // the three car parks at Linnahall: either side of the promenade and south of Rumbi (src/world/tln/linnahallpark.js)
  linnahallAround = TALLINN ? createLinnahallAround(scene, world, { shadows: !isTouch }) : null;   // Tallink's head office, the Circle K station, Kultuurikatel (src/world/tln/linnahallaround.js)
  vegtind = TALLINN ? createVegtind(scene, world, { shadows: !isTouch }) : null;   // the Aegna catamaran at the Linnahall pier's west quay (src/world/tln/vegtind.js)
  ferries = TALLINN ? createFerries(scene, world, { shadows: !isTouch }) : null;   // Megastar and the Silja Europa at the passenger port (src/world/tln/ferries.js)
  estoniaPst = TALLINN ? createEstoniaPst(scene, world, { shadows: !isTouch }) : null;   // the Estonia theatre's square: the opera, Solaris and the concert hall, the Draamateater, Pärnu mnt 7, Teatri väljak, Islandi väljak 1 (src/world/tln/estoniapst.js)
  ravala = TALLINN ? createRavala(scene, world, { shadows: !isTouch }) : null;   // Rävala puiestee: Radisson Collection, Rävala pst 4 and 5, SEB, Maakri torn, the Tornimäe towers, the brick house at Maakri 19 (src/world/tln/ravala.js)
  kanga = TALLINN ? createKanga(scene, world, { shadows: !isTouch }) : null;   // Tartu mnt into town and the Stockmann corner: the long houses, the hotel at 29, Kanga, Stockmann, the towers, Jaani seek (src/world/tln/kanga.js)
  liivalaia = TALLINN ? createLiivalaia(scene, world, { shadows: !isTouch }) : null;   // Liivalaia: Luminor, the wooden houses at 39-43, Arter, the Olümpia, Liivalaia 40 and 42 (src/world/tln/liivalaia.js)
  tartuPronksi = TALLINN ? createTartuPronksi(scene, world, { shadows: !isTouch }) : null;   // the junction by Stockmann: kerbs, islands, crossings, lines, traffic lights (src/world/tln/tartupronksi.js)
  linnahallGate = TALLINN ? createLinnahallGate(scene, world) : null;     // the neon arrows at the Linnahall spawn on Mere puiestee (src/world/tln/linnahallgate.js)
  piritaTee = TALLINN ? createPiritaTee(scene, world, { shadows: !isTouch }) : null;   // Pirita tee from Russalka toward Pirita: the separators and posts of its bus lanes (src/world/tln/piritatee.js)
  kadaka = TALLINN ? createKadaka(scene, world, { shadows: !isTouch }) : null;   // Kadaka tee 3a: the workshop row's front, its car park, the chimney (src/world/tln/kadaka.js)
  tartuMntSide = TALLINN ? createTartuMntSide(scene, world, { shadows: !isTouch }) : null;   // Tartu mnt out of town: the LED speed signs, the median's rail and twin lamps, the noise walls at Mõigu (src/world/tln/tartumntside.js)
  peetriRow = TALLINN ? createPeetriRow(scene, world, { shadows: !isTouch }) : null;   // the Peetri dealer row's fronts to Tartu mnt: Møller, Intrac, MotorCenter, Läike tee 2 (src/world/tln/peetrirow.js)
  laagri = TALLINN ? createLaagriKart(scene, world, { shadows: !isTouch }) : null;   // the Laagri kart centre: the track on the supermarket's roof, the old car park ramp up to it (src/world/tln/laagrikart.js)
  pikakari = TALLINN ? createPikakari(scene, world, { shadows: !isTouch }) : null;   // the end of Paljassaare tee at Pikakari beach: the car parks, the roundabout, the willow avenue (src/world/tln/pikakari.js)
  nommeTurg = TALLINN ? createNommeTurg(scene, world, { shadows: !isTouch }) : null;   // Nõmme market, Turu plats 5 and the red footbridge (src/world/tln/nommeturg.js)
  selver = TALLINN ? createSelver(scene, world, { shadows: !isTouch }) : null;         // Pirita Selver, its cone tower and the Neste station at the lap's last corner (src/world/tln/selver.js)
  peetriSouth = TALLINN ? createPeetriSouth(scene, world, { shadows: !isTouch }) : null;   // Olerex Peetri on Tartu mnt: the shop, the canopy, the pylon, the rail (src/world/tln/peetrisouth.js)
  peetriEast = TALLINN ? createPeetriEast(scene, world, { shadows: !isTouch }) : null;   // the Mõigu junction at Peetri: Pirosmani, the signal gantry, Intrac's machines and sign, cars at Møller (src/world/tln/peetrieast.js)
  peetriNorth = TALLINN ? createPeetriNorth(scene, world, { shadows: !isTouch }) : null;   // Tartu mnt at Raudkivi: Circle K, the advertising frames (src/world/tln/peetrinorth.js)
  peetriSelver = TALLINN ? createPeetriSelver(scene, world, { shadows: !isTouch }) : null;   // Peetri Selver by Tartu mnt, its car park and the Neste Express station (src/world/tln/peetriselver.js)
  fahle = TALLINN ? createFahle(scene, world, { shadows: !isTouch }) : null;   // Fahle by Tartu mnt: the tower and its glass box, the limestone quarter, the old wall, the chimneys, Tartu mnt 85 (src/world/tln/fahle.js)
  sikupilli = TALLINN ? createSikupilli(scene, world, { shadows: !isTouch }) : null;   // Sikupilli Prisma's front to Tartu mnt, its roof name and pylon (src/world/tln/sikupilli.js)
  jarvevana = TALLINN ? createJarvevana(scene, world, { shadows: !isTouch }) : null;   // Tartu mnt past the Peterburi tee viaduct: the Peugeot and Lexus dealers, the mural, the railway bridge's signs (src/world/tln/jarvevana.js)
  rxPlace = PARNU ? createRallycross(scene, world, { shadows: !isTouch, phone: isTouch }) : null;   // the Audru rallycross's tyres and finish line (src/world/prn/rallycross.js)
  audruPlace = PARNU ? createAudru(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sound: (level) => audio.rubber?.('bounce', level) }) : null;   // the Audru circuit's white edge lines, kerbs, pit wall and tyre walls (src/world/prn/audru.js)
  // the sponsors' banners round it open their sites, the Anderson's ones counted as their own (src/world/prn/audruads.js, 'aa')
  if (audruPlace) bindAudruAds(() => audruPlace.adMeshes, camera, canvas, (id, url) => (id && adViews ? adViews.open(id, url) : window.open(url, '_blank', 'noopener')));
  prnHome = PARNU ? createAudruHome(scene, world) : null;   // the floating pills over Audru's spawn (src/world/prn/audruhome.js)
  prnPits = PARNU ? createAudruPits(scene, world, { shadows: !isTouch, shine: RICH && !isTouch }) : null;   // the pit buildings to the paddock: tower, garages, red stairs (src/world/prn/audrupits.js)
  prnPaddock = PARNU ? createAudruPaddock(scene, world, { shadows: !isTouch, shine: RICH && !isTouch, phone: isTouch }) : null;   // the service yard, the paddock's tents, the pit lane's open garages and clutter (src/world/prn/audrupaddock.js)
  prnEntry = PARNU ? createAudruEntry(scene, world, { shadows: !isTouch, shine: RICH && !isTouch, phone: isTouch }) : null;   // the way in from road 102 to the paddock and the first hairpin's tyre and plank barrier (src/world/prn/audruentry.js)
  audruFar = PARNU ? createFarPlace(scene, { x: 60, z: 40 }) : null;   // the circuit out of a phone's memory while the car is over 2 km off (src/world/farplace.js)
  prnBeach = PARNU ? createBeach(scene, world, { shadows: !isTouch }) : null;   // Rannahotell, the Mud Baths, the beach café (src/world/prn/beach.js)
  prnMud = PARNU ? createMudBaths(scene, world, { shadows: !isTouch }) : null;   // the Mud Baths' old house, its garden and Suve Steffani (src/world/prn/mudbaths.js)
  prnOldTown = PARNU ? createOldTown(scene, world, { shadows: !isTouch }) : null;   // Tallinn Gate, the Red Tower, the two churches (src/world/prn/oldtown.js)
  prnCentre = PARNU ? createCentre(scene, world, { shadows: !isTouch }) : null;   // Endla, the Concert Hall, Port Artur, Koidula (src/world/prn/centre.js)
  prnRiver = PARNU ? createRiver(scene, world, { shadows: !isTouch }) : null;     // the mole's boulders, the yacht harbour, Ammende and Kuursaal colours (src/world/prn/river.js)
  prnRuutli = PARNU ? createRuutli(scene, world, { shadows: !isTouch }) : null;   // Rüütli street's house fronts (src/world/prn/ruutli.js)
  prnAkadeemia = PARNU ? createAkadeemia(scene, world, { shadows: !isTouch }) : null;   // south of the bridge: the flag lawn, the towered blocks, the library, Endla's sides (src/world/prn/akadeemia.js)
  prnKuninga = PARNU ? createKuninga(scene, world, { shadows: !isTouch }) : null;     // Akadeemia 7, Kuninga 3a and 1, the villa, the hostel on Lõuna (src/world/prn/kuninga.js)
  prnLouna = PARNU ? createLounaTn(scene, world, { shadows: !isTouch }) : null;      // Lõuna tn's north side to Nikolai, Nikolai 17, the fences (src/world/prn/lounatn.js)
  prnNikolai = PARNU ? createNikolai(scene, world, { shadows: !isTouch }) : null;   // St Elisabeth's walls, Nikolai 24/1, Steffani's terrace, Nikolai 13 (src/world/prn/nikolai.js)
  prnLounaEast = PARNU ? createLounaEast(scene, world, { shadows: !isTouch }) : null;   // Lõuna tn east to Kuninga: murals, Pühavaimu 19, Lõuna 20, Café Grand (src/world/prn/lounaeast.js)
  prnSupeluse = PARNU ? createSupeluse(scene, world, { shadows: !isTouch }) : null;   // Supeluse and Suvituse: the villas, Wasa, the kiosk, Villa Johanna, Mere pst 14 (src/world/prn/supeluse.js)
  prnPuha = PARNU ? createPuhavaimu(scene, world, { shadows: !isTouch }) : null;   // old town: Pühavaimu, the Sõõrikubaar, the Hospidali lane (src/world/prn/puhavaimu.js)
  prnRaekoda = PARNU ? createPrnRaekoda(scene, world, { shadows: !isTouch }) : null;   // old town: the town hall corner, Uus 6, Malmö 19, Nikolai 7 to 12 (src/world/prn/prnraekoda.js)
  prnTammsaare = PARNU ? createTammsaare(scene, world) : null;   // Tammsaare puiestee's middle: the lawn either side of the path (its trees are the map's, tammsaareWorld)
  prnRuutliEast = PARNU ? createRuutliEast(scene, world, { shadows: !isTouch }) : null;   // old town: Rüütli 45, 40 and 40a, Pärnu Hotell, Rüütli 31's oriel (src/world/prn/ruutlieast.js)
  prnHaigla = PARNU ? createHaigla(scene, world, { shadows: !isTouch }) : null;   // Pärnu Haigla: painted fronts, the entrance's name, flags (src/world/prn/haigla.js)
  prnRiiaMnt = PARNU ? createRiiaMnt(scene, world, { shadows: !isTouch }) : null;   // Riia mnt and Papiniidu tn: Riia Maja, Mai Ärimaja, Kaubamajakas and on (src/world/prn/riiamnt.js)
  prnPapsaare = PARNU ? createPapsaare(scene, world, { shadows: !isTouch, busy: () => !!(race?.running || raceMode?.ghost || raceMode?.pin || stage?.running || velo?.running || rx?.running) || piritaLapping() }) : null;   // Papsaare junction: Olerex, roundabout, Circle K, Coop, green noise walls (src/world/prn/papsaare.js)
  prnPortArtur = PARNU ? createPortArtur(scene, world, { shadows: !isTouch }) : null;   // old town: Port Artur 1, the brick warehouse, Pikk 11 and 12, Hommiku 3 (src/world/prn/portartur.js)
  prnLai = PARNU ? createPrnLai(scene, world, { shadows: !isTouch }) : null;   // old town's Lai/Aia end: Pikk 12a, the church on Aia, Lai 15, Lai 18 (src/world/prn/lai.js)
  prnVillas = PARNU ? createVillas(scene, world, { shadows: !isTouch }) : null;   // Ammende villa, the promenade's benches, Vallikäär (src/world/prn/villas.js)
  prnPlaces = PARNU ? createPlaces(scene, world, { shadows: !isTouch }) : null;   // Pärnu Keskus, bus station, Tervise Paradiis (src/world/prn/places.js)
  prnKuursaal = PARNU ? createKuursaal(scene, world, { shadows: !isTouch }) : null;   // the Kuursaal: its pavilions, the Tanker veranda, the hall, the gables (src/world/prn/kuursaal.js)
  prnSild = PARNU ? createSild(scene, world, { shadows: !isTouch }) : null;   // Kesklinna sild: pavements, rails, pylons, lamps (src/world/prn/kesklinnasild.js)
  prnRaama = PARNU ? createRaama(scene, world, { shadows: !isTouch }) : null;
  prnRaamaSild = PARNU ? createRaamaSild(scene, world, { shadows: !isTouch }) : null;   // Rääma sild's white arch (src/world/prn/raamasild.js)   // the Tallinna mnt / Rääma / Jannseni junction (src/world/prn/raama.js)
  prnPlaces2 = PARNU ? createPlaces2(scene, world, { shadows: !isTouch }) : null;   // Estonia spas, Ravispaa, Rannastaadion, museums, market, Koidula museum, Strand, Tervis, song bowl (src/world/prn/places2.js)
  prnFronts = PARNU && (!PRN_PREVIEW || params.get('roadfronts') === '1' || params.get('houses') === '0') ? createRoadFronts(scene, world, { shadows: !isTouch }) : null;
  rplTown = RAPLA ? createRaplaTown(scene, world, { shadows: !isTouch, water: (geo, y) => water.addPiece(geo, y) }) : [];   // Rapla town's hand-made places (src/world/rpl/town.js)
  trackWoods = woodsReady ? await woodsReady.then((d) => (d ? createTrackWoods(scene, world, d, { phone: isTouch || !!xlow, tight: tightPhone, send: sendTex, others: RAPLA ? () => rplGreen?.own?.() ?? null : null }) : null)) : null;   // the wood floor along the laps of Tallinn, Tartu and Pärnu, built in the garage (src/world/trackwoods.js)
  if (RAYS_ANEW) sunRays.start(renderer, world, { kit: realTreeKit, houses: HOUSES, cast: quality.treeShadows });      // (what stands between the sun and the ground, one picture that goes along with the car: src/rays/canopy.js)
  rplShade = TREE_PIC && !NEW_RAYS ? createClearShade(renderer, world, { phone: isTouch || !!xlow, sunOffset: lights.sunOffset, cast: quality.treeShadows, ...(HML ? { mid: [-148, 164], size: 800, px: tightPhone ? 1024 : 2048 } : {}) }) : null;   // the woods' long shadows round Rapla's tracks and Ahvenisto's lap as one picture (src/world/rpl/clearshade.js)
  rplGreen = RAPLA && RICH && params.get('undergrowth') !== '0' ? createRaplaUndergrowth(scene, world, { phone: isTouch || !!xlow, send: sendTex }) : null;   // the shrubs under the woods round the kart track (src/world/rpl/undergrowth.js)
  tartuParts = TOWN_PREVIEW && buildBuildings.houses && params.get('houseparts') !== '0' ? (await import('./world/tartu/houseparts.js')).createTartuParts(scene, world, buildBuildings.houses, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex }) : null;      // casings, tin roofs, steps, gutters on the houses near the car (src/world/tartu/houseparts.js)
  rigaParts = RIGA && tartuParts ? parts.riga.createTenements(scene, world, buildBuildings.houses, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex }) : null;      // Riga's tenements' own parts near the car (src/world/riga/tenements.js)
  const laneOpts = { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex };
  rigaOld = !tartuParts || params.get('oldtown') === '0' ? null : RIGA ? parts.riga.createOldTown(scene, world, buildBuildings.houses, laneOpts)
    : EE_MORE && !RAPLA ? parts[CITY].createOldLanes(scene, world, buildBuildings.houses, { ...laneOpts, came: () => tartuParts.again() }) : null;      // the Old Town's signs, neon, lines of lights, gateways (src/world/riga/oldtown.js)
  rigaTimber = tartuParts?.timber ? parts[CITY].createTimber(scene, world, buildBuildings.houses, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex }) : null;      // its wooden houses' carved cases, gables, verandas (src/world/riga/timber.js)
  rigaPetals = RIGA && NEW_TREES ? parts.riga.createPetals(scene, world, { phone: isTouch || !!xlow, pave }) : null;      // under its chestnuts and lilacs, and in a car's wake (src/world/riga/petals.js)
  prnYards = TOWN_GREEN && params.get('yards') !== '0' ? (await import('./world/prn/yards.js')).createYards(scene, world, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex }) : null;      // the gardens' fences, measured, a car knocks them down (src/world/prn/yards.js)
  prnGreens = TOWN_GREEN && buildBuildings.houses && params.get('greens') !== '0' ? (await import('./world/prn/greens.js')).createGreens(scene, world, buildBuildings.houses, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex, lamps: (fn, x, z, r) => props?.lamps?.(fn, x, z, r) }) : null;      // the gardens, the dunes, the coastal meadow, the hedges' shoots (src/world/prn/greens.js)
  vantaa = VANTAA ? createVantaa(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;       // Vantaa's kart track: its kerbs, tyre walls, rock wall, paddock (src/world/hel/vantaa.js)
  vanamoisa = VANAMOISA ? createVanamoisa(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;      // the Vanamõisa ringrada's lines and what stands beside it (src/world/tartu/vanamoisa.js)
  hmlTrack = HML ? createAhvenisto(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sun: lights.sunOffset, sound: (level) => audio.rubber?.('bounce', level), rattle: (kind, level) => audio.rubber?.(kind, level) }) : null;
  thunder = HEL ? createThunder(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sun: lights.sunOffset, clunk: (kind, level) => audio.cover?.(kind, level) }) : null;          // Helsinki Thunder's walls, boards and stands (src/world/hel/thunder.js)
  raketti = HEL && HEL_PREVIEW ? createRaketti(scene, world, { shadows: !isTouch, note: (t, ms) => hud.note(t, ms), clunk: (kind, level) => audio.cover?.(kind, level) }) : null;      // Linnanmäki's tower that shoots a car up (src/world/hel/raketti.js)
  bikernieki = RIGA ? createBikernieki(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sun: lights.sunOffset }) : null;   // the Biķernieki circuit's walls, fences, stands and kerbs (src/world/riga/bikernieki.js)
  bikRxHalo = RIGA ? createBikRxHalo(scene, world) : null;       // (its rallycross's glowing edges)
  bikDriftHalo = RIGA ? parts.riga.createBikDriftHalo(scene, world) : null;      // (and its drift course's; driftRuns says when)
  // (the gate at its start, whose sides lead to the speedway and the rallycross: src/world/riga/bikgate.js; not while a timed lap runs)
  if (RIGA && params.get('bikgate') !== '0') bikGate = parts.riga.createBikGate(scene, world, { off: gateOff, go: gateGo, phone: isTouch });
  speedHalo = RIGA ? createSpeedHalo(scene, world) : null;       // (the speedway's)
  speedway = RIGA ? createSpeedway(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sun: lights.sunOffset, renderer, fine: !isTouch && !xlow && !liteWhy && !LEAN && CHIP !== 'old' }) : null;   // the speedway oval beside its start straight (src/world/riga/speedway.js)
  between = RIGA ? createBetween(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, renderer, fine: !isTouch && !xlow && !liteWhy && !LEAN && CHIP !== 'old' }) : null;   // what lies between it and the circuit (src/world/riga/between.js)
  // its Anderson's boards open the taproom's page, counted as their own (src/world/hel/thunderads.js, 'ht')
  if (thunder) bindThunderAds(() => thunder.adBoards, camera, canvas, (url) => (adViews ? adViews.open('ht', url) : window.open(url, '_blank', 'noopener')));
  helMetro = HEL ? createMetro(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;             // the metro's viaduct and station over it (src/world/hel/metro.js)
  skywheel = HEL_PREVIEW ? createSkywheel(scene, world, { shadows: !isTouch, note: (t, ms) => hud.note(t, ms) }) : null;      // the SkyWheel that takes a car once round (src/world/hel/skywheel.js)
  helRails = (NEW_PREVIEW || TLN_PREVIEW) && params.get('rails') !== '0' ? createHelRails(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, when: RIGA ? null : tramsNear }) : null;      // the railway, the trams' tracks and all their wires (src/world/hel/rails.js)
  helStations = helRails && createHelStations(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, when: RIGA ? null : tramsNear });      // the platforms, the trains at them, the trams at their stops (src/world/hel/stations.js)
  helTunnels = HEL ? createTunnels(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;      // the road tunnels under its hills (src/world/hel/tunnels.js)
  rigaRiver = RIGA ? createRigaRiver(scene, world, { phone: isTouch, shadows: !isTouch }) : null;      // the embankment's parapet and steps, the railway bridge's arches, boats and ships (src/world/riga/river.js)
  railLines = (RIGA ? createRigaLines : HEL && helStations ? createHelLines : TALLINN && helRails ? createTlnLines : null)?.(scene, { phone: isTouch || !!xlow, shadows: !isTouch, send: sendTex, when: tramsNear }) || null;      // Riga's, Helsinki's and Tallinn's trams and trains (src/world/lines.js)
  tramTunnel = TALLINN && helRails && createTramTunnel(scene, world, { shadows: !isTouch });      // (its mouths by the airport)
  helQuays = BORN_NEW ? createQuays(scene, world) : null;                       // the walls of the quays, and the paving on to their edge (src/world/hel/quays.js)
  hmlWalks = HML ? createKerbWalks(scene, world, { shadows: !isTouch }) : null;      // the raised sidewalks' pilot block (src/world/hml/kerbwalk.js)
  hmlKerbs = HML ? createWalks(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;      // the whole city's kerbs and raised walks (src/world/hml/walks.js)
  if (hmlKerbs) await hmlKerbs.load(walksReady);
  nature = createNature ? createNature(scene, world, { phone: isTouch || !!xlow, sun: lights.sunOffset, send: sendTex, road: (x, z, d) => bigmap?.nearestRoad(x, z, d), scare: railLines?.passing, keep: () => !!piritaHold() }) : null;      // fallen leaves, moss, reeds, birds: Finland's two cities (src/world/fin/nature.js); Riga's birds (src/world/riga/birds.js); Estonia's four cities with ?fin=1
  hmlTown = HML ? createHmlTown(scene, world, { shadows: !isTouch }) : null;      // the town hall and the station's painted fronts (src/world/hml/town.js)   // the Ahvenisto circuit's lines, rails and pit wall (src/world/hml/ahvenisto.js)
  hmlParts = HML ? createHouseParts(scene, world, world.meta.height, { phone: isTouch || !!xlow, shadows: !isTouch, skip: hmlTown.painted, send: sendTex, nearer: buildBuildings.nearer }) : null;      // porches, balconies, gutters on the houses near the car (src/world/hml/houseparts.js)
  alive = ROOMS ? parts[CITY].createAlive(scene, world, { phone: isTouch || !!xlow, send: sendTex, parts: () => hmlParts || tartuParts }) : null;      // Helsinki's and Hämeenlinna's rooms behind the windows, the light they throw on the pavement, neon (src/world/alive.js)
  lampStands();
  ambience?.build(world, buildBuildings.houses, lampLight ? () => lampLight.near : null, [groundMist]);      // (the steam and the mist want the houses, the ground and the water; Riga's its houses and its ground)
  rplKart = RAPLA ? createRaplaKart(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow, sound: (level) => audio.rubber?.('bounce', level) }) : null;   // Rapla's kart track: its kerbs, tyre rows, wrapped bundles, paddock (src/world/rpl/kart.js)
  rplHome = RAPLA ? createRaplaHome(scene, world) : null;   // the floating KART and SUPERMOTO pills over Rapla's spawn (src/world/rpl/home.js)
  rplSm = RAPLA ? createSupermoto(scene, world, { shadows: !isTouch, phone: isTouch || !!xlow }) : null;   // Rapla's SUPERMOTO lap: its bridge over the pit lane and the start straight (src/world/rpl/supermoto.js)
  tapaCross = TAPA ? createTapaCross(scene, world, { sun: lights.sunOffset, shadows: !isTouch, phone: isTouch || !!xlow, renderer, fine: !isTouch && !xlow && !liteWhy && !LEAN && CHIP !== 'old', water: (geo, y) => { const m = water.addPiece(geo, y); waterMirror?.watch([m]); return m; } }) : null;   // Tapa's autocross track: its tyres, boards and tapes (src/world/tln/tapacross.js)
  fkKart = TALLINN ? createFkKart(scene, world, { shadows: !isTouch }) : null;   // the FK Keskus outdoor kart track by Harku lake (src/world/tln/fkkart.js)
  kopliLiinid = TALLINN ? createKopliLiinid(scene, world, { shadows: !isTouch }) : null;   // Kopli liinid's houses and lanes and the seaside promenade (src/world/tln/kopliliinid.js)
  laike = TALLINN ? createLaike(scene, world, { shadows: !isTouch }) : null;     // the Mercedes and Tesla dealers on Läike tee in Peetri (src/world/tln/laike.js)
  airport = TALLINN ? createAirport(scene, world, { shadows: !isTouch }) : null;   // the airport: the departures deck and its ramps, the terminal's front, the parking house, two Concordes, the apron's markings (src/world/tln/airport.js)
  haridus10 = hand(createHariduse10)(scene, world, { shadows: !isTouch });
  katoliku = hand(createKatoliku)(scene, world, { shadows: !isTouch });
  katoliku2 = hand(createKatoliku2)(scene, world, { shadows: !isTouch });
  veskiFronts = hand(createVeskiFronts)(scene, world, { shadows: !isTouch });
  noela = hand(createNoela)(scene, world, { shadows: !isTouch });
  raadi = hand(createRaadi)(scene, world, { shadows: !isTouch });
  raadi2 = hand(createRaadi2)(scene, world, { shadows: !isTouch });
  raadi3 = hand(createRaadi3)(scene, world, { shadows: !isTouch });
  raadi4 = hand(createRaadi4)(scene, world, { shadows: !isTouch });
  louna = hand(createLounakeskus)(scene, world, { shadows: !isTouch });
  louna2 = hand(createLounakeskus2)(scene, world, { shadows: !isTouch });
  louna3 = hand(createLounakeskus3)(scene, world, { shadows: !isTouch });
  louna4 = hand(createLounakeskus4)(scene, world, { shadows: !isTouch });
  louna5 = hand(createLounakeskus5)(scene, world, { shadows: !isTouch });
  turu = hand(createTuru)(scene, world, { shadows: !isTouch });
  turu2 = hand(createTuru2)(scene, world, { shadows: !isTouch });
  turu3 = hand(createTuru3)(scene, world, { shadows: !isTouch });
  turu4 = hand(createTuru4)(scene, world, { shadows: !isTouch });
  turu5 = hand(createTuru5)(scene, world, { shadows: !isTouch });
  ulikooli = hand(createUlikooli)(scene, world, { shadows: !isTouch });
  ulikooli2 = hand(createUlikooli2)(scene, world, { shadows: !isTouch });
  ulikooli3 = hand(createUlikooli3)(scene, world, { shadows: !isTouch });
  ulikooli4 = hand(createUlikooli4)(scene, world, { shadows: !isTouch });
  ulikooli5 = hand(createUlikooli5)(scene, world, { shadows: !isTouch });
  narva = hand(createNarva)(scene, world, { shadows: !isTouch });
  narva2 = hand(createNarva2)(scene, world, { shadows: !isTouch });
  narva3 = hand(createNarva3)(scene, world, { shadows: !isTouch });
  narva4 = hand(createNarva4)(scene, world, { shadows: !isTouch });
  narva5 = hand(createNarva5)(scene, world, { shadows: !isTouch });
  narva6 = hand(createNarva6)(scene, world, { shadows: !isTouch });
  narva7 = hand(createNarva7)(scene, world, { shadows: !isTouch });
  aovere = hand(createAovere)(scene, world, { shadows: !isTouch });
  aovere2 = hand(createAovere2)(scene, world, { shadows: !isTouch });
  aovere3 = hand(createAovere3)(scene, world, { shadows: !isTouch });
  ulikooliPaint = hand(createUlikooliPaint)(scene, world);
  ulenurmePaint = hand(createUlenurmePaint)(scene, world);
  aoverePaint = hand(createAoverePaint)(scene, world);
  rehetare = hand(createRehetare)(scene, world, { shadows: !isTouch });
  rattasepa = hand(createRattasepa)(scene, world, { shadows: !isTouch });
  turu6 = hand(createTuru6)(scene, world, { shadows: !isTouch });
  astelpaju = hand(createAstelpaju)(scene, world, { shadows: !isTouch });
  laiFronts = hand(createLaiFronts)(scene, world, { shadows: !isTouch });
  kvissentali2 = hand(createKvissentali2)(scene, world, { shadows: !isTouch });
  arukula = hand(createArukula)(scene, world, { shadows: !isTouch });
  lennujaam = hand(createLennujaam)(scene, world, { shadows: !isTouch });
  erm = hand(createErm)(scene, world, { shadows: !isTouch, placeHaze: !!HAZE, plainTone: PLAIN_TONE });
  // (off the ERM's roof: how far the car flew, shown once it is down: src/world/ermjump.js)
  // (and each jump to the server's board with its replay, src/world/ermroof.js; the Rocket too since Martin 1 Dec 2026,
  // "enable tesla here", with its THRUST and FLIP since 2 Dec; the message then says the jump's place)
  ermJump = TARTU ? createErmJump({
    roofAt: (x, z) => erm.roofAt(x, z),
    // (what the car is over, as its physics asks: a touch it is in the air again from, the ground gone from under it, is no landing)
    groundAt: (x, z, y) => world.groundAt(x, z, y + 0.4),
    show: (j) => hud.toast(jumpText(j), 4000, { jump: true }),
    pose: (c, out) => mp.pose(c, out),
    send: (j, tr, spec, at) => {
      const id = spec?.id;
      if (!id || !mp.online) return;
      mp.sendJump(j, tr, id, at).then((r) => { if (r?.kept && r.place) hud.toast(`ERM JUMP ${j.m.toFixed(1)} M · ${ordinalOf(r.place)} ON THE BOARD`, 3500, { jump: true }); });
    },
    keep: (j, tr, spec, at) => { if (spec?.id) mp.keepJump(j, tr, spec.id, at); },
  }) : null;
  // (a lap of the TV tower's terrace to the server's board with its replay, src/world/tln/towerlap.js: sent when it
  // beats this name's line there; the message then says its place)
  towerLap = teletorn ? createTowerLap({
    pose: (c, out) => mp.pose(c, out),
    send: (l, tr, spec) => {
      const id = spec?.id;
      if (!id || !mp.online) return;
      const me = (mp.name || '').toLowerCase(), had = mp.towerLaps?.find((r) => r.name.toLowerCase() === me);
      if (had && had.ms <= l.ms) return;
      mp.sendTowerLap(l, tr, id).then((r) => { if (r?.kept && r.place) hud.toast(`TERRACE LAP ${(l.ms / 1000).toFixed(2)} S · ${ordinalOf(r.place)} ON THE BOARD`, 3500); });
    },
  }) : null;
  kaupmehe = hand(createKaupmehe)(scene, world, { shadows: !isTouch });
  raadiManor = hand(createRaadiManor)(scene, world, { shadows: !isTouch });
  vaksali = hand(createVaksali)(scene, world, { shadows: !isTouch });
  lennuakadeemia = hand(createLennuakadeemia)(scene, world, { shadows: !isTouch });
  ulenurme = hand(createUlenurme)(scene, world, { shadows: !isTouch });
  ulenurmeKonsum = hand(createUlenurmeKonsum)(scene, world, { shadows: !isTouch });
  road3 = hand(createRoad3)(scene, world);
  kaluri = hand(createKaluri)(scene, world, { shadows: !isTouch });
  raadiPark = hand(createRaadiPark)(scene, world, { lite: isTouch || !!xlow });   // the park's stones (its young trees: raadiParkTrees)
  raadiStart = hand(createRaadiStart)(scene, world, { shadows: !isTouch });   // Narva mnt beside the rally start: islands, guard rail, the Tartu vald board
  isaJaPoeg = hand(createIsaJaPoeg)(scene, world, { shadows: !isTouch });   // the Isa ja poeg bronze at the first corner
  riia2 = hand(createRiia2)(scene, world, { shadows: !isTouch });
  riia3 = hand(createRiia3)(scene, world, { shadows: !isTouch });
  riia4 = hand(createRiia4)(scene, world, { shadows: !isTouch });
  riia5 = hand(createRiia5)(scene, world, { shadows: !isTouch });
  riia6 = hand(createRiia6)(scene, world, { shadows: !isTouch });
  riia7 = hand(createRiia7)(scene, world, { shadows: !isTouch });
  kuperjanovi2 = hand(createKuperjanovi2)(scene, world, { shadows: !isTouch });
  ravila = hand(createRavila)(scene, world, { shadows: !isTouch });
  ravila2 = hand(createRavila2)(scene, world, { shadows: !isTouch });
  ravila3 = hand(createRavila3)(scene, world, { shadows: !isTouch });
  // (not in Pärnu: it lays the ground at each edge of the lap level with the lap's middle, right for a street the map
  // has levelled, but the Audru circuit keeps the lidar's banking and crossfall, so each edge's height nodes stood 10
  // to 60 cm off the tarmac beside them: waves along both edges and a bumpy line by the pit wall, Martin 5 Dec 2026.
  // The circuit's shoulders are in its map squares already, tools/race/audru-ground.py.
  // Not in Rapla either: the kart track has its real tilt since 13 Dec 2026, and the two metres past each white line lie
  // in the track's own plane in its map squares, tools/race/rapla-ground.py)
  if (!PARNU && !RAPLA && !HML && !BORN_NEW) levelTrackShoulders(world);          // before the ground of a sector is built from its heights
  // Each wheel on its own ground (src/cars/physics.js: a wheel on the grass has the grass's grip, and its axle's grip is
  // shared between its two wheels as their load is). Pärnu has had it since 9 Dec 2026, for the grass behind the Audru
  // circuit's kerbs; Rapla's kart track and every city made after it get it by this line (Martin, 14 Dec 2026: "yes it
  // should be like audru, make this a default for future tracks too"). In Tartu and Tallinn each axle's middle speaks
  // for both its wheels, as it did when their boards were driven.
  world.wheelGround = !TARTU && !TALLINN;
  // The wheels turn further against a slide, 50 degrees where they stopped at 34 before (physics.js world.oppLock), in
  // every city. Martin 14 Dec 2026, with Rapla's drift scores: "a rapla-only change for allowing just a otuch more steering
  // angle aswell for opposite lock" (40 degrees); told that a grassroots drift car has 45 to 55 and a pro car 60 to 70:
  // "lets go for 50 yes", then 60 in Rapla, then "you know, lets go for only this 50 degree steering lock allowance to all
  // tracks". Nothing changes for a car that grips or a key held into a turn, so a lap's time is as before; ?opplock=0
  // the old stops.
  // Rapla more: 60 for every car and 70 for a rear-drive one (Martin 19 Dec 2026: "Let's add more steering lock for rwd
  // cars for drift?", then "let other tracks be reverted to the 50 and increase the lock in rapla ... general lock at 60,
  // but lets increase rwd lock to 70"); ?opplock=N and ?rwdlock=N other figures (0: none), ?opplock=0 the old stops.
  // And 85 for a powerful rear-drive one, 150 kW a tonne and more (Martin 20 Dec 2026: "on rapla kart, perhaps 15 more
  // degrees of oppostie lock for higher power rwd cars"): the M3, F40, Carrera GT, LFA, GT3 RS and the rocket; the 190E
  // (90) and the bus keep 70. ?hotlock=N another figure (0: none).
  // And how fast the wheels turn against a slide on keys, buttons and a pad (physics.js world.oppRate), degrees a second: 90 in the
  // stadium area of Ahvenisto. Rapla had that for half an hour on 23 Dec 2026, and simulated KART laps on keys came out 1 to 4 s slower
  // with it in powerful cars, a tap against a small slide turning the wheels too far. Martin: "if it has impact on current lap times,
  // then leave it", then "or perhaps yes for bigger slides only? ... and do not add that quick of a steering as ahvenisto, slighlty
  // slowe": so Rapla has WIDE, only from 20 degrees of slide on and whole from 40, and those laps are as quick as they were.
  // And all of Riga steers as Rapla, angles and quickness (`raplas`; Martin, 29 Dec 2026: "add little bit of a quicker steering to riga
  // aswell", picked after simulated laps of Biķernieki's circuit and rallycross track: as quick as before with fewer mistakes, where
  // the stadium area's was slower in the Carrera GT).
  // ?opprate=N another figure (0: the game's own, as in every other city) and ?oppfrom=N where it begins (0: at once), in these cities whole.
  const QUICK = 90, WIDE = 70, WIDE_FROM = 20, fig = (k, most, d) => params.has(k) ? Math.max(0, Math.min(most, +params.get(k) || 0)) : d;
  const raplas = RAPLA || RIGA;
  if (raplas || HML) {
    world.oppRate = fig('opprate', 400, raplas ? WIDE : 0) * Math.PI / 180;
    world.oppFrom = fig('oppfrom', 60, raplas ? WIDE_FROM : 0) * Math.PI / 180;
  }
  if (params.get('opplock') !== '0') {
    const kart = { all: 60, rwd: 70, hot: 85 }, town = 50, own = ['opplock', 'rwdlock', 'hotlock'].some((k) => params.has(k));
    const ol = params.has('opplock') ? +params.get('opplock') : raplas ? kart.all : town;
    const rl = params.has('rwdlock') ? +params.get('rwdlock') : raplas ? kart.rwd : 0;
    const hl = params.has('hotlock') ? +params.get('hotlock') : raplas ? kart.hot : 0;
    if (ol > 0) world.oppLock = ol * Math.PI / 180;
    if (rl > 0) world.oppLockRwd = rl * Math.PI / 180;
    if (hl > 0) { world.oppLockHot = hl * Math.PI / 180; world.hotKw = 150; }
    // (and Rapla's in the stadium area of Ahvenisto, where the drift layout is, the town's own everywhere else in
    // Hämeenlinna: Martin, 23 Dec 2026, src/race/ahvlock.js. Figures given in the address hold everywhere)
    // (and the quick steering with it, unless the address says how fast)
    // (and over the whole of Vantaa's kart track Rapla's angles and Rapla's quickness, 70 degrees a second from 20 degrees of slide on:
    // Martin, 24 Dec 2026, "Rapca steering angles and quickness for the whole kart track too"; the town's own everywhere else in Helsinki)
    if (VANTAA && !own) { world.lockZone = kartLock(world, town, kart, params.has('opprate') ? null : WIDE); world.oppFrom = fig('oppfrom', 60, WIDE_FROM) * Math.PI / 180; world.hotKw = 150; }
    if (HML && !own) { world.lockZone = stadiumLock(world, town, kart, params.has('opprate') ? null : QUICK); world.hotKw = 150; }
    // (and the quick steering in Riga from 20 m past Biķernieki's gate to the start line, where one drifts: Martin, 2 Jan 2027, src/race/bikdriftsteer.js)
    if (RIGA && !own && !params.has('opprate') && !params.has('oppfrom')) {
      const r = Math.PI / 180;
      driftSteer = parts.riga.createDriftSteer(world, { gate: parts.riga.BIK_GATE, usual: { rate: WIDE * r, from: WIDE_FROM * r }, quick: { rate: QUICK * r, from: 0.1 } });
      world.lockZone = driftSteer.step;
    }
  }
  if (TARTU) levelEmajoeWall(world);              // the strip from the kerb to the garden wall, level with the street
  if (TARTU) levelKontserdimaja(world);                       // and the pavements up Vanemuise to its stone wall and the concert house
  // A square of the map has arrived: its ground, houses, trees, markings, walls, bridges, props and signs.
  // In steps (src/jobs.js): done in one go it was 50 to 140 ms on a fast machine, a pause in the drive each time.
  world.onSectorLoad((s) => {
    const H = s.H, here = () => s.state === 'ready' && s.H === H;       // not unloaded (or loaded afresh) meanwhile
    s.job = jobs.add(function* () {
      yield* terrain.addSectorSteps(s);
      if (!here()) return;
      const houses = yield* buildBuildings.steps(s);
      if (!here()) { houses?.geometry.dispose(); return; }
      s.bMesh = houses;
      if (s.bMesh) scene.add(s.bMesh);
      yield; if (!here()) return;
      const tree = yield* buildTrees.steps(s);        // (in steps: how deep in a wood each tree stands, scenery.js)
      if (!here()) { tree?.dispose(); return; }
      s.tree = tree;
      if (s.tree) scene.add(s.tree.group);
      yield; if (!here()) return;
      s.low = buildLow(s);
      if (s.low) scene.add(s.low);
      yield; if (!here()) return;                     // (a step each: the hitch line named 'sector' on a phone, 18 Dec 2026)
      const marks = yield* buildMarks.steps(s);
      if (!here()) { marks?.geometry.dispose(); return; }
      s.marks = marks;
      if (s.marks) scene.add(s.marks);
      yield; if (!here()) return;
      const walls = yield* buildWalls.steps(s);
      if (!here()) { walls?.geometry.dispose(); return; }
      s.walls = walls;
      if (s.walls) scene.add(s.walls);
      yield; if (!here()) return;
      s.decks = buildDeckBodies(world, s);
      if (s.decks) scene.add(s.decks);
      yield; if (!here()) return;
      attachProps(s, (g) => { if (s.props || !here()) { g.userData.dispose?.(); return; } s.props = g; scene.add(g); });
      yield; if (!here()) return;
      attachSigns(s, (g) => { if (s.signs || !here()) { g.userData.dispose?.(); return; } s.signs = g; scene.add(g); });
    }, 'sector');
  });
  world.onSectorUnload((s) => {
    s.job?.cancel(); s.job = null;
    terrain.removeSector(s);
    if (s.bMesh) { scene.remove(s.bMesh); s.bMesh.geometry.dispose(); s.bMesh.userData.dispose?.(); s.bMesh = null; }
    if (s.tree) { scene.remove(s.tree.group); s.tree.dispose(); s.tree = null; }
    if (s.low) { scene.remove(s.low); s.low.userData.dispose(); s.low = null; }
    if (s.marks) { scene.remove(s.marks); s.marks.geometry.dispose(); s.marks = null; }
    if (s.walls) { scene.remove(s.walls); s.walls.geometry.dispose(); s.walls = null; }
    if (s.decks) { scene.remove(s.decks); s.decks.userData.dispose(); s.decks = null; }
    if (s.props) { scene.remove(s.props); s.props.userData.dispose(); s.props = null; }
    if (s.signs) { scene.remove(s.signs); s.signs.userData.dispose(); s.signs = null; }
  });
  // the game starts on the race track, just before its last corner (Uueturu at the Ülikooli crossing)
  const sp = createTrack().spawn;
  // (in Tallinn on the paving left of Rummu tee, facing the drive to the velodrome, the link to the hotlap half right:
  // Martin 1 Dec 2026, src/world/tln/velodroom.js START)
  // (in Pärnu where the rallycross's diagonal leaves the circuit, both tracks right ahead: Martin 8 Dec 2026,
  // src/world/prn/audruhome.js; the AUDRU CIRCUIT button keeps the circuit's own spot before its last corner)
  // (in Rapla on KART's tarmac before its last corner, the spot of H and START: Martin 19 Dec 2026, "any rapla drop in,
  // switch from any other city directly, from garage etc etc, should bw spawned in this one general place"; the grid
  // until then, src/world/rpl/home.js. The KART button too since that evening, he: "Kart also to spawn in regular place
  // so you can start s flying lap w momentum already")
  // (at Biķernieki where Martin's car stood in his picture, before the gate: src/world/riga/bikgate.js)
  circuitPose = RIGA ? parts.riga.BIK_START : { x: sp.x + Math.cos(sp.yaw) * 1.5, z: sp.z + Math.sin(sp.yaw) * 1.5, yaw: sp.yaw };
  world.meta.start = TALLINN ? { x: veloStart.x, z: veloStart.z, heading: veloStart.yaw } : PARNU ? { x: AUDRU_HOME.x, z: AUDRU_HOME.z, heading: AUDRU_HOME.yaw } : RAPLA ? { x: RAPLA_HOME.x, z: RAPLA_HOME.z, heading: RAPLA_HOME.yaw } : { x: circuitPose.x, z: circuitPose.z, heading: circuitPose.yaw };
  const s0 = world.meta.start;
  const loads = [world.loadAround(s0.x, s0.z, 200)];
  if (resume?.pose) loads.push(world.loadAround(resume.pose.x, resume.pose.z, 200));
  if (!params.has('drive') && !params.has('nointro') && !still && !resume) {
    intro = createIntro(world, { fixed: fixedIntro, shot: params.has('shot') ? +params.get('shot') : null, cam: params.get('stillcam')?.split(',').map(Number) ?? null,
      shots: params.get('drone') === 'loop' ? null : droneShots(CITY), pick: params.has('dshot') ? +params.get('dshot') : null, hold: params.has('dhold') });   // (src/intro.js DRONE_SHOTS)
    introFocus = intro.start();
    loads.push(world.loadAround(introFocus.x, introFocus.z, 450));
  }
  await Promise.all(loads);
  water = createWater(world, { clear: WATER_CLEAR, shore: SHORE.value > 0 });
  scene.add(water.group);
  waterMirror?.watch(water.group.children);
  edge = createEdgeGrid(world);
  scene.add(edge.group);
  barTo(80, 86, 4);

  const s = world.meta.start;
  startPose = { x: s.x, z: s.z, yaw: s.heading, y: world.heightAt(s.x, s.z) };
  const startTrack = createTrack();
  // (Rapla's spare spots go back along KART's lap from the general spot, two side by side, as Tartu's do from its start)
  startSpots = PARNU ? [{ ...startPose, d: 0 }, ...AUDRU_SLOTS] : RAPLA ? startSlots({ ...startTrack, spawnI: startTrack.nearest(startPose.x, startPose.z).i }, startPose, false) : startSlots(startTrack, startPose, !HML && !RIGA);
  // (Tallinn: the paving from the start pad onto the lap counts as the start's, as Tartu's bays do)
  // (Rapla and Pärnu: from the general spawn, not the grid or the circuit's own spot; the lane began 35 and 12 m past that
  // spawn, so a car put there passed through nobody but for 2 and 5 s. And in Tallinn, Pärnu and Rapla the way to the second
  // lap's line too, Martin 22 Dec 2026)
  lane = createStartLane(RAPLA || PARNU ? { ...startTrack, spawnI: startTrack.nearest(startPose.x, startPose.z).i } : startTrack, (i) => race?.edgeShift(i), PARNU || RAPLA || HML || BORN_NEW ? null : BAYS,
    TALLINN ? (x, z) => veloLink(x, z, 2) : PARNU ? audruApron : null,
    TAPA ? ((way) => (x, z) => veloDrive(x, z, 2) || RX_RULES.inCorridor(x, z) || way(x, z))(courseWay(RX_RULES, 78)) : TALLINN ? (x, z) => veloDrive(x, z, 2) : PARNU ? courseWay(RX_RULES, 1020) : RAPLA ? courseWay(RX_RULES, 286) : VANTAA || VANAMOISA ? courseWay(RX_RULES, RX_RULES.SPAWN_I) : RIGA ? ((way) => (x, z) => !!speedLap?.way(x, z) || way(x, z))(courseWay(RX_RULES, 986)) : null);
  // (and a car standing before a lap's line is in nobody's way, however they came there: src/race/gatezone.js; the velodrome's
  // way in is its drive and tunnel, on the oval everybody passes through everybody; Majoraadi's circle takes a car to its line)
  const rf = RX_RULES.FINISH_I;
  startGates = createStartGates([beforeLine(startTrack.P, 0, startTrack.HW[0]), PARNU || RAPLA || RIGA || RX_FAR ? beforeLine(RX_RULES.P, rf, Math.max(RX_RULES.WL[rf], RX_RULES.WR[rf]), 60) : null,
    TALLINN ? veloDrive : null, RIGA ? (x, z, hl) => !!speedLap?.gate(x, z, hl) : null, RAADI ? { pts: [stageStart], r: 40 } : null].filter(Boolean));
  hud = createHud(world);
  if (otherTab) { otherTab = false; tellOtherTab(); }    // (heard before there was a screen to say it on)
  rocketUi = createRocketUi({ pad: $('#rocketpad'), dial: $('#rocketdial'), bar: $('#thrust'), fan: $('#fan'), touch: isTouch, keys: () => {
    const a = ctl === pads.state ? pads.active : null;
    return a ? `${buttonName(a.gp, a.prof.btn.boost)} THRUST · ${buttonName(a.gp, a.prof.btn.flip)} FLIP` : 'SHIFT THRUST · X FLIP';
  } });
  world.greenAt = createGroundTone(renderer, terrain, COVER).greenAt;      // (how green the ground is where a tyre marks it)
  skids = createSkidMarks(world, { phone: isTouch || !!xlow });
  if (CAR_SHADE) carShade = createCarShade(scene, { phone: isTouch });
  if (carShade && TARTU) carShade.also.push(janese.bmw);
  skids.setSun(lights.sunOffset);
  scene.add(skids.mesh);
  smoke = createSmoke(world);
  applyFx();
  scene.add(smoke.points);
  plumes = createPlumes();
  scene.add(plumes.mesh);
  const chimed = {};
  mp = createMultiplayer({
    scene, camera, toast: (t, ms) => hud.toast(t, ms),
    // (this page can drive the drag strip: others may challenge it to a drag race, src/race/drag.js)
    drags: DRAG || DRAG_CALL,             // (phones too since 2 Dec 2026: UP and DOWN buttons, src/race/drag.js touch)
    dragging: () => !!drag?.busy,
    faded: DRAG ? (id) => (drag?.busy ? drag.faded(id) : null) : null,
    foe: DRAG ? () => drag?.foe || '' : null,
    // (a connection that went silent and was opened again: how often, on /stats)
    onSilent: () => stats.count('silent'),
    // (the ERM jump board changed: the panel by the roof and LAP TIMES' tab, src/world/ermboard.js)
    onJumps: () => { jumpBoard?.render(); if (board?.open) board.render(); },
    // (the TV tower terrace's lap board changed: the panel on the terrace, src/world/tln/towerboard.js)
    onTowerLaps: () => towerBoard?.render(),
    // (Rapla's drift board, src/race/driftscore.js: LAP TIMES follows it while open; a lap that got onto it says its place)
    onDrifts: (top) => { race?.driftBoard?.(top, mp?.name); rx?.driftBoard?.(top, mp?.name); driftRuns?.board(top, mp?.name); if (board?.open) board.render(); else board?.card?.(); },
    onDriftKept: ({ pts, place }) => hud.toast(`DRIFT ${pts} · ${place}${place % 100 >= 11 && place % 100 <= 13 ? 'TH' : ['TH', 'ST', 'ND', 'RD'][place % 10] || 'TH'} ON THE DRIFT BOARD`, 4200),
    // (other players' cars are copies of one built car of each kind: see instanceCarModel)
    lodOf: (g) => carModels?.carLod?.(g) || null,
    buildModel: (id) => { try { return carModels ? carModels.instanceCarModel(id) : buildPlaceholder(CARS[id]); } catch (e) { console.warn('remote car', id, e); return buildPlaceholder(CARS[id]); } },
    // is the first one of this kind built yet (it is built away from the page: see requestCarModel)?
    // now: needed at once; without a worker build it here, unless that would stutter the drive
    modelReady: (id, now) => !carModels || carModels.requestCarModel(id, now || mode !== 'drive' || document.hidden),
    onBoard: () => { race?.refreshBest(); board?.render(); },
    onPeople: (kind, name, old) => {
      // (with many online, people come and go all the time: one chime of a kind in 8 s, none past 20 online)
      if ((kind === 'join' || kind === 'leave') && mp.count <= 20 && performance.now() - (chimed[kind] || -1e9) > 8000) { chimed[kind] = performance.now(); audio.chime?.(kind); }
      people?.event(kind, name, old);
    },
    // our lap timer is running (or we are in a race): the others see it and their cars pass through ours
    stage: RAADI,
    // (a nearby ghost car's see-through shader, compiled before it is first used)
    warm: (obj) => warmer.ready(obj),
    // (on the Raadi stage from the start clock on: everybody starts from the same spot, so two players waiting
    // at the line would sit inside each other and push; Martin 2026-11-24, ready for many on the stage)
    inp: () => inpNow(),                 // (what drives our car, in its flags: the mark beside our name for a spectator)
    lost: () => lostMs,                  // (the time the game lost to long frames: the server's race check reads by it)
    // (where another car's timed lap is, for its tag in the online list: Martin 1 Dec 2026, "PIRITA and VELODROME and
    // then some icon which would indicate hotlapping"; the Majoraadi stage's runs have their own group there)
    hotTrack: (x, z, yaw) => (PARNU ? 'AUDRU' : RAPLA ? 'RAPLA' : HML ? 'AHVENISTO' : HEL ? (VANTAA && rxBox(x, z, 60) ? 'VANTAA' : 'THUNDER') : RIGA ? (speedLap?.here(x, z) ? 'SPEEDWAY' : bikRxWay(x, z, yaw) ? 'BIKERNIEKI RX' : 'BIKERNIEKI') : TALLINN ? (veloOval(x, z) ? 'VELODROME' : TAPA && rxBox(x, z) ? 'TAPA' : 'PIRITA') : stage && Math.hypot(x - 2660, z - 470) < 600 ? '' : VANAMOISA && rxBox(x, z) ? (RX_PRACTICE ? '' : 'VANAMÕISA') : 'TOOMEMÄGI'),
    // (a timed lap or stage run on: its start is told to the server again after a lost connection, multiplayer.js lapMark)
    lapOn: () => !!race?.running || !!velo?.running || !!stage?.running || !!rx?.running || !!speedLap?.running,
    hotlap: () => ((!!race?.running || !!stage?.running || stage?.phase === 'count' || !!velo?.on || !!velo?.running || !!rx?.running || !!speedLap?.running || !!driftRuns?.on) && mode === 'drive') || !!raceMode?.ghost,
    // (on the Pirita velodrome, lap clock running or not, Martin 1 Dec 2026: "being on the track makes you invisible so
    // you can always hotlap")
    // just put on the start and still on the lap's road before the line: the same, without the glow (Martin 25 Nov)
    // (or put somewhere a moment ago, by R, the map or a start: nobody is bumped by a car that appears beside them)
    // (and on the drag strip's line or on a run there: nobody bumps a drag racer, src/race/drag.js)
    fresh: () => (!!lane?.on || performance.now() - placedAt < 2000 || !!drag?.busy) && mode === 'drive',
    gate: startGates,
    // (Pirita-Kose: on the way from the start to the line the glow shows as on a hotlap, Martin 1 Dec 2026: "if i spawn
    // back to kloostrimetsa start then make me halo if im on the way to the start finish to start a flying lap")
    // (and Pärnu's from the AUDRU CIRCUIT spot before the last corner to the line, 9 Dec 2026)
    outlap: () => !TARTU && !!lane?.on && mode === 'drive',
    racing: (id) => !!raceMode?.racing(id),
    place: (id) => raceMode?.place(id) || 0,
    winner: (id) => !!raceMode?.winner(id),
    onRace: (r) => raceMode?.message(r),
    onRecord: () => audio.chime?.('record'),
    // (the server did not believe a time's drive: it is not on the board, and the driver is told so)
    onRefused: () => hud.toast('TIME NOT SAVED', 4500),
    // a thumbs up (src/kudos.js): the sign on the receiver's car wherever it is in view, ours or another's
    onKudos: (from, to) => {
      const who = from === mp.id ? { name: mp.name, colour: ME_COLOUR } : { name: mp.nameOf(from), colour: mp.colourOf(from) };
      const on = to === mp.id ? (model ? { group: model.group, car: carId } : null) : mp.carOf(to);
      // (ours: the airy chord as the big sign goes up, one at a time, see kudos.show)
      if (on && who.name) kudos.show(on.group, on.car, who, to === mp.id ? () => audio.chime?.('kudos') : null);
      // (and who it was, a moment on the right of the screen: src/kudonote.js, Martin 2026-11-27)
      if (to === mp.id && who.name) kudoNote.show(who.name, who.colour);
    },
    // another player's horn (V), heard where their car is; not under the big map, as their engines
    // (kind null: they let go of the key)
    onHorn: (id, kind) => {
      if (kind) audio.hornFrom(id, kind, () => (mode === 'drive' && !bigmap?.isOpen ? mp.poseOf(id) : null), camera);
      else audio.hornFromEnd(id);
    },
    // one taken back (src/carlike.js): its big sign goes if it is still up or waiting
    onUnkudos: (from, to, name) => {
      const on = to === mp.id ? (model ? { group: model.group } : null) : mp.carOf(to);
      if (on) kudos.cancel(on.group, from === mp.id ? mp.name : name);
    },
    // phones, old computers and the low graphics levels draw other cars whole only nearer
    low: () => isTouch || !!xlow || lowRung(),
    // phones build other players' cars only near, and only a few kinds (memory)
    lean: () => isTouch,
    wholeKinds: wholeCars,
    dropModel: (id) => carModels?.dropCarModel(id, freeModel),
    onPlate: (p) => { if (model) setCarPlate(model, p); },
    // the drag strip: its lanes and runs, and the other driver's place 30 times a second (src/race/drag.js)
    onDrag: (m) => (m.t !== 'dp' && dragLive?.message(m), m.t === 'dp' ? drag?.heard(m.id, m.a) : m.op === 'hist' ? (m.e?.k === 'd' && (dragLast = m.e), dragHist?.add(m.e), drag?.heardHist(m.e)) : m.op === 'histrp' ? dragHist?.hasReplay(m.id)
      : m.op === 'rpk' ? (dragRpKey = { run: String(m.run || ''), id: m.id, k: String(m.k || ''), at: performance.now() }) : drag ? drag.message(m) : dragCall?.message(m)),
    dragPose: DRAG ? (id, p, s) => drag?.dragPose(id, p, s) : null,
  });
  if (tabAside) mp.rest();                      // (taken over by another tab while this one loaded)
  // (a jump off the ERM's roof whose page was gone before it was sent, src/net/multiplayer.js keepJump: sent now, and said once somebody drives)
  else if (TARTU) mp.sendKeptJump().then((r) => {
    if (!r?.kept) return;
    const id = setInterval(() => {
      if (mode !== 'drive' || driveBarUp) return;
      clearInterval(id);
      hud.toast(`ERM JUMP ${r.m.toFixed(1)} M${r.place ? ` · ${ordinalOf(r.place)} ON THE BOARD` : ' SAVED'}`, 5000, { jump: true });
    }, 1000);
  });
  people = createPeople({ mp, onFocus: (x, z) => bigmap.focus(x, z), votes: () => raceMode?.voteMarks(),
    onKudos: () => {},
    // (from the big map's list, a second click on a name: the map closes first, then the camera goes to them)
    onWatch: (id) => { if (bigmap?.isOpen) closeMap(); if (id) watch?.start(id); else watch?.stop(); }, watching: () => watch?.id || null,
    // (desktop: those on a timed Majoraadi run, listed under the MAJORAADI pill, while watching a car too)
    staged: () => (stage ? (mp.hotNear(2660, 470, 600, stageIds), stageIds) : null),
    // (?tln=1: the other city's players, from the answer its room gives the city button's count; its line takes you there)
    others: () => (TLN_FLAG ? board?.others() : null),
    onCity: (city) => { if (mode !== 'drive') return; if (bigmap?.isOpen) closeMap(); switchCity(null, city); },
    // (?drag=1, desktops: the drag mark beside a name challenges that driver to a drag race, src/race/drag.js)
    onDrag: DRAG ? (id, name) => { if (bigmap?.isOpen) closeMap(); return drag?.challenge(id, name); } : null,
    // (the big map's list: who drag races at Ülenurme now, under the players, src/race/draglive.js)
    dragRoster: () => dragLive?.html(true) || '', dragVer: () => dragLive?.ver || 0 });
  watch = createSpectate({
    touch: isTouch, mp, world, toast: (t, ms) => hud.toast(t, ms), racing: (id) => !!raceMode?.racing(id),
    // (the lap's own json, as race.js's scorer has it: race.track is the lap worked out, without its pts and hw; until 20 Dec
    // 2026 a drift replay's score threw here every frame and never showed)
    driftTrail: HML || RIGA ? (rp) => parts[CITY].runTrail(rp.frames, dimsOf(CARS[rp.car]), holdOf(CARS[rp.car])) : RAPLA || VANTAA ? (rp) => driftTrail(VANTAA ? VANTAA_LAP : LAP_JSON, rp.frames, dimsOf(CARS[rp.car]), holdOf(CARS[rp.car])) : null,
    busy: () => mode !== 'drive' || !!overlayOpen(),
    // (not in the middle of your own race, nor while the car is being put somewhere)
    canStart: () => {
      if (mode !== 'drive' || dropping || respawning) return false;
      if (raceMode?.holding || raceMode?.ghost) { hud.toast('NOT DURING YOUR RACE', 1800); return false; }
      return true;
    },
    onStart: (o, first) => {
      drone?.land(true);
      if (first) {
        // your own car waits where it is, stopped; a lap or a stage run in progress ends
        car.vx = car.vy = car.yawRate = 0;
        race?.cancel('LAP CANCELLED');
        stage?.rest();
        if (!o.rp?.drag) drag?.cancel();           // (a drag race's own replay: the race stays as it was after, its banner and slip)
        closeOverlays();
      }
      shrinker?.jump(scene, o.pose[0], o.pose[1]);
    },
    onJump: (p, o) => jumpBehind(p, o),
    onStop: () => {
      watchSpec = null;
      ways?.back();                              // (Ahvenisto's shared road is our own car's again)
      // (a drag race's replay ends with the watching, whichever way out: START, R, Esc, the garage. Left set, our own car
      // stayed out of every frame drawn after, Martin 3 Dec 2026: "watched replay twice, then START, blank car")
      if (dragRp) { dragRp = null; document.body.classList.remove('dragrp'); }
      hud.setCar(car.spec); hud.setTyres(tyres);
      if (watchJump) return;                     // (JUMP TO PLAYER: place() puts the camera and the pictures there itself)
      camYaw = car.yaw; camSnap = true; droneYaw = car.yaw; droneDir.set(Math.sin(car.yaw), -Math.cos(car.yaw));
      shrinker?.jump(scene, car.x, car.z);
      if (!world.ready(car.x, car.z)) getReady();
    },
  });
  const screenAt = (x, y, z) => {
    const v = new THREE.Vector3(x, y, z).project(camera);
    if (!(v.z < 1) || Math.abs(v.x) > 1.2 || Math.abs(v.y) > 1.2) return null;
    const r = canvas.getBoundingClientRect();
    return { x: r.left + (v.x + 1) / 2 * r.width, y: r.top + (1 - v.y) / 2 * r.height };
  };
  // (a timed lap of the circuit begins on a clean road where a rallycross shares it: Biķernieki, Audru)
  const lapNear = { d: Infinity, d2: Infinity, i: -1, t: 0 };
  const onLapRoad = (x, z) => { const n = race.track.nearest(x, z, -1, 20, lapNear); return n.i >= 0 && n.d < race.track.HW[n.i] + 0.5; };
  race = createRace({
    world, scene, toast: (t, ms, o) => hud.toast(t, ms, o),
    rec: createRecorder(mp.pose),
    // (in a race the tree-gap cut at the start of Baeri gets its NICE CUT! too, src/race/nicecut.js)
    racing: () => !!raceMode?.ghost,
    also: HML || RIGA ? () => !!driftRuns?.shown : null,
    silent: () => !!ways?.on,
    // (Pärnu: on a rallycross lap only the rallycross's halo shows, src/world/prn/rxhalo.js)
    look: seenTrack,      // (another car watched: its lap's edges, not ours)
    edgesOff: () => !!rx?.running || bikRxOn() || !!speedLap?.running || !!ways?.on || !!driftRuns?.alone || (RIGA && !!(raceMode?.ghost || raceMode?.holding)),
    // (Riga's races are the rallycross's: no lap of the circuit begins in one)
    noLap: () => RIGA && !!raceMode?.ghost,
    // (where a point of the world is on the screen, for the drift score's fly-up marks; null behind the camera)
    screenAt,
    // (Rapla's drift score's very slight sounds, src/audio.js drift)
    sound: (k, n) => audio.drift(k, n),
    // (the lap's finish and each start of the lap timer are told to the server as they happen: it times the lap itself)
    onLap: (lap, info) => { timedOn('toome'); mp.lapMark('f', lap.ms - (lap.pen || 0) * 1000); mp.submitLap(lap, info?.trace); stats.lap('finish', lap.car); raceMode?.lap(lap, info); },
    // (Pirita-Kose: a lap given up after 15 s sends its drive so far, for the worn line; Martin 1 Dec 2026, src/race/laplines.js;
    // the Audru circuit's since 5 Dec, and Rapla's kart track's after 5 s since 13 Dec)
    onPart: lineAll(CITY) ? (trace, kind, car) => mp.sendPart(trace, car || carId, kind) : null,
    // (each split and the finish, with the car's record there, to those watching this car: multiplayer.js lapTell)
    onSplit: (t, rec, fin) => mp.lapTell(fin ? 'f' : 'c', t * 1000, rec != null ? rec * 1000 : null),
    onEvent: (k, cps) => {
      // (Ahvenisto: turned off onto the rallycross's gravel; the clock those watching us see goes on, it is that lap's)
      if (ways?.leaving) { if (!rx.counting) mp.lapTell('x'); stats.lap('off', cps); return; }
      if (k === 'start') { mp.lapMark('s'); mp.lapTell('s'); lapMove = ''; timedOn('toome'); driftRuns?.line(); if (RIGA || PARNU) sweepTyres(world, onLapRoad); }
      if (k === 'off' || k === 'cut' || k === 'jump' || k === 'reset' || k === 'missed') mp.lapTell('x');
      // (the game stats: a lap that reached its first checkpoint, in which car; a lap ended by a jump, why it jumped)
      if (k === 'cp1') { stats.lap('cp1', carId); return; }
      stats.lap(k, cps, k === 'jump' ? lapMove || 'other' : undefined); if (k === 'jump') lapMove = '';
      if ((k === 'off' || k === 'cut' || k === 'jump') && !RIGA) raceMode?.out(k);
      // (a Rocket starts every timed lap of its own with a full tank, so laps compare; in a race the tank is filled at the lights only)
      if (k === 'start' && car.rocket && !raceMode?.ghost) refillTank(car.spec.id);
    },
    refFor: (id, cp) => mp.refFor(id, cp),
    bestFor: (id) => {
      const net = mp.bestFor(id);
      let mine = null;
      for (const l of race.laps) if (l.car === id && (!mine || l.ms < mine.ms)) mine = { ms: l.ms, name: mp.name };
      return net && (!mine || net.ms <= mine.ms) ? net : mine;
    },
  });
  if (RAPLA) race.driftBoard(mp?.drifts, mp?.name);
  // Ahvenisto's drift runs, in the lap's own panel (Martin, 25 Dec 2026: "so that both drift and track are dirvable at the same time")
  if ((HML || RIGA) && parts[CITY].createDriftRuns) {
    driftRuns = parts[CITY].createDriftRuns({
      scene, world, race, rec: createRecorder(mp.pose), screenAt, sound: (k, n) => audio.drift(k, n),
      racing: () => !!raceMode?.ghost || !!raceMode?.holding, silent: () => !!ways?.on || (RIGA && (!!rx?.running || !!rx?.counting || !!bikernieki?.rxOn)), look: seenTrack, halo: hmlTrack?.driftHalo || bikDriftHalo,
      lapsOff: (asked) => { if (race.running) race.cancel(asked ? '' : 'THRUST · LAP CANCELLED', false, 'off', asked); if (rx?.counting) rx.cancel(); }, sign: hmlTrack?.forkSign,
      onMark: (e, ms) => mp.runMark(e, ms), onRun: (run, trace) => mp.sendRun(run, trace),
      onEvent: (k) => { if (k === 'start') timedOn('toome'); },
    });
    driftRuns.board(mp?.drifts, mp?.name);
  }
  // the Pirita velodrome's lap (Martin 1 Dec 2026): over its line, timed, to the server under the track 'velo'
  if (TALLINN) velo = createVeloLap({
    rec: createRecorder(mp.pose),
    // (not while a Pirita-Kose lap or a race is on)
    // (and in a velodrome race its laps are timed as ever, Martin 3 Dec 2026: "show still the timer on top during races")
    canStart: () => mode === 'drive' && !watch?.active && !race?.running && (!raceMode?.ghost || !!raceMode?.veloRace) && !raceMode?.holding,
    looping: () => !!raceMode?.velo?.looping,
    // (every lap's drive and the laps given up, for the velodrome's skid marks and worn line later: src/race/laplines.js
    // LINE_VELO; a race's penalty loops left out of the drive)
    onPart: LINE_VELO ? (trace, kind, id) => mp.sendVeloLine(trace, id || carId, { part: kind }) : null,
    onSplit: (t, rec, fin) => mp.lapTell(fin ? 'f' : 'c', t * 1000, rec != null ? rec * 1000 : null),
    onLap: (lap, info) => {
      timedOn('velo'); mp.lapMark('f', lap.ms - (lap.pen || 0) * 1000);
      if (LINE_VELO && info.trace) mp.sendVeloLine(info.trace, lap.car, { ms: lap.ms, pen: lap.pen || 0 });
      stats.short('velo', 'finish', lap.car);
      if ((info.send || info.record) && !lap.loop) mp.submitLap(lap, info.trace);
      // (the NEW LAP RECORD / NEW PERSONAL BEST banners of a Pirita-Kose lap: Martin 1 Dec 2026, "when lap finished show
      // all the diffs and times etc as in the end of the toomemäe timed lap"; no race is on while a velodrome lap runs; they chime themselves)
      if (raceMode) raceMode.lap(lap, { rec: info.record, prev: info.prev, own: info.mine });
      else if (info.record) audio.chime?.('lapRecord');
    },
    onEvent: (k) => {
      if (k === 'lap') { mp.lapMark('s'); mp.lapTell('s'); timedOn('velo'); if (car.rocket) refillTank(car.spec.id); }
      if (k === 'cancel') mp.lapTell('x');
      // (the game stats: each lap clock started, a lap cancelled by its rules, a lap given penalty seconds)
      if (k === 'lap' || k === 'cancel' || k === 'pen') stats.short('velo', k === 'lap' ? 'start' : k === 'cancel' ? 'x' : 'pen');
    },
    bestFor: (id) => mp.bestFor(id, 'velo'),
    refFor: (id, cp) => mp.refFor(id, cp, 'velo'),
  });
  // the Audru rallycross's lap (Martin 7 Dec 2026: "red is then the timing / finish line"): over its line, timed, to
  // the server under the track 'rx' since 8 Dec 2026 ("add rallycross to the lap times board under pärnu"), as the
  // velodrome's: its start and finish marks for the server's clock, only your bests sent, the record's drive checked
  // again there (worker/rxcheck.js)
  // (Rapla, 14 Dec 2026: its SUPERMOTO gravel lap the same way, Rapla's room's track 'rx': src/race/smrules.js)
  // (and Tapa's autocross, 23 Dec 2026, Tallinn's room's: src/race/taparules.js)
  // (which is a practice track until src/race/tapapractice.js says otherwise: timed and judged, nothing kept or sent)
  // (and Vantaa's kart track, 24 Dec 2026, Helsinki's room's, with Rapla's drift score: src/race/vantaarules.js, driftscore.js; a
  // practice track too since 26 Dec, its result up for 5 s and not even the visit's: src/race/vantaapractice.js)
  // (and Ahvenisto's, 25 Dec 2026, Hämeenlinna's room's, whose clock is quiet until the car turns onto the gravel: src/race/ahvtracks.js)
  // (and Biķernieki's, 27 Dec 2026, Riga's room's: the circuit's line driven the other way, and Riga's races are driven on it: src/race/bikrxrules.js, bikrxrace.js)
  if (PARNU || RAPLA || HML || RIGA || RX_FAR) rx = createRxLap({
    ...(RIGA ? { rules: BIKRX_RX, names: { lg: 'RALLYCROSS', sm: 'RX' }, key: 'kvissuroam.rxLaps.riga', own: (x, z) => circD(x, z) > CIRC_ON || bikRxWay(x, z, car.yaw),
      onStop: (kind) => { if (raceMode?.ghost) raceMode.out(kind); } } : {}),
    ...(VANTAA ? { rules: VANTAA_RX, names: { lg: 'VANTAA KART', sm: 'VK' }, key: 'kvissuroam.rxLaps.helsinki', practice: RX_PRACTICE, brief: RX_PRACTICE, drift: { scene, lap: VANTAA_LAP, screenAt, sound: (k, n) => audio.drift(k, n) } } : {}),
    ...(VANAMOISA ? { rules: VANAMOISA_RX, names: { lg: 'VANAMÕISA RINGRADA', sm: 'VANAMÕISA' }, key: 'kvissuroam.rxLaps.tartu', practice: RX_PRACTICE } : {}),
    ...(TAPA ? { rules: RX_RULES, names: { lg: RX_PRACTICE ? 'TAPA' : 'TAPA AUTOCROSS', sm: 'TAPA' }, key: 'kvissuroam.rxLaps.tallinn', practice: RX_PRACTICE } : {}),
    ...(HML ? { rules: AHVRX_RX, names: { lg: 'RALLYCROSS', sm: 'RX' }, key: 'kvissuroam.rxLaps.hameenlinna', quiet: () => !ways?.on } : {}),
    ...(RAPLA ? { rules: SM_RULES, names: { lg: 'SUPERMOTO', sm: 'SM' }, key: 'kvissuroam.rxLaps.rapla', own: smOwn } : {}),
    rec: createRecorder(mp.pose),
    // (every lap's drive and the laps given up, for the course's racing line later: src/race/laplines.js LINE_RX)
    onPart: RX_PRACTICE ? null : (trace, kind, id) => mp.sendRxLine(trace, id || carId, { part: kind }),
    onSplit: (t, rec, fin) => mp.lapTell(fin ? 'f' : 'c', t * 1000, rec != null ? rec * 1000 : null),
    // (an Audru circuit hotlap on does not stop it: driven over to the rallycross mid-lap, the circuit's lap is given up as the
    // car crosses the rallycross's line and its lap starts there; Martin 9 Dec 2026: "if i am on a hot lap in audru circuit and
    // before the end decide to drive over to the rallycross track, then cancel my circuit lap and start my cross lap when going
    // over the start line of the cross track". Never in a race: raceMode.ghost)
    canStart: () => mode === 'drive' && !watch?.active && (RIGA || !raceMode?.ghost) && !raceMode?.holding,
    // (nor on a drift run at Biķernieki, whose loop is driven against the rallycross's way: its panel took the screen there with WRONG WAY · TURN ROUND; Martin, 2 Jan 2027)
    hidden: () => !HML && (!!race?.running || (RIGA && !!driftRuns?.drifting)),
    // (the banners of a record or a personal best; never during a race of ours, where a lap is the race's finish)
    onLap: (lap, info) => {
      timedOn('rx');
      stats.short('rx', 'finish', lap.car);
      if (RX_PRACTICE) return;
      mp.lapMark('f', lap.ms - (lap.pen || 0) * 1000);
      if (info.trace) mp.sendRxLine(info.trace, lap.car, { ms: lap.ms, pen: lap.pen || 0 });
      // (its split times under the server's way of naming checkpoints: their points, comma between)
      // (a lap with a drift score always goes, as KART's do: a lap sideways is a slow one, seldom a best time)
      if ((info.send || info.record || lap.drift != null) && !lap.loop) mp.submitLap({ ...lap, cp: lap.splits ? RX_CPS.join(',') : undefined }, info.trace);
      if (raceMode && (RIGA || !raceMode.ghost)) raceMode.lap(lap, { rec: info.record, prev: info.prev, own: info.mine });
      else if (info.record) audio.chime?.('lapRecord');
    },
    onEvent: (k) => {
      // (the circuit's lap given up without a toast: the rallycross's panel, the one shown from here, says so; its drive so far
      // goes as a given-up lap's, and the start mark that follows is this lap's, so the server times the rallycross lap)
      // (Ahvenisto: the line is the circuit's own, whose lap has just told of the start: createRace's onEvent)
      if (HML && k !== 'cancel' && k !== 'pen') return;
      if (k === 'start' && race?.running) { race.cancel(RAPLA ? 'KART LAP CANCELLED' : 'CIRCUIT LAP CANCELLED', false, 'reset', true); rx.note(RAPLA ? 'KART LAP CANCELLED' : 'CIRCUIT LAP CANCELLED'); }
      if (k === 'lap') { if (!RX_PRACTICE) mp.lapMark('s'); mp.lapTell('s'); timedOn('rx'); if (car.rocket) refillTank(car.spec.id); }
      if (k === 'cancel') mp.lapTell('x');
      // (the game stats since Pärnu's launch, as the velodrome's: lap clocks started, laps cancelled, laps given seconds)
      if (k === 'lap' || k === 'cancel' || k === 'pen') stats.short('rx', k === 'lap' ? 'start' : k === 'cancel' ? 'x' : 'pen');
    },
    bestFor: (id) => (RX_PRACTICE ? null : mp.bestFor(id, 'rx')),
    refFor: (id) => (RX_PRACTICE ? null : mp.refFor(id, RX_CPS.join(','), 'rx')),
  });
  if (VANTAA) rx.driftBoard?.(mp?.drifts, mp?.name);
  // the Biķernieki speedway's, a track of its own in Riga's room beside the circuit (Martin, 27 Dec 2026: src/race/speedlap.js)
  if (RIGA) speedLap = parts.riga.createSpeedTrack({ race, mp, raceMode: () => raceMode, audio, stats, driving: () => mode === 'drive' && !watch?.active, car: () => car, timedOn, onStart: () => { if (car.rocket) refillTank(car.spec.id); } });
  if (HML) ways = createTracks({ race, rx, halo: hmlTrack?.halo, sign: hmlTrack?.startSign, racing: () => !!(raceMode?.ghost || raceMode?.holding || raceMode?.pin),
    onGravel: (timed) => { if (timed) { timedOn('rx'); stats.short('rx', 'start'); } }, onLeft: () => mp.lapTell('x'), drifting: () => !!driftRuns?.drifting });
  if (RAADI) world.gravelAt = stageGravel;          // (the stage's gravel eases into the grass beside it)
  if (RAADI) stage = createStage({
    phone: isTouch || !!xlow, world, scene, camera, toast: (t, ms) => hud.toast(t, ms),
    // (on the line for a new run: R goes back only to spots of this run, never to one from before it further along the stage)
    // (from further than the stage is built from, or before it was: GETTING READY stays until the stage and the
    // places round its start are built and on the graphics card, and the start lights wait for it. Martin 26 Nov,
    // short hitches in the first seconds of a run after MAJORAADI: "load a bit longer before you show the car")
    place: (pose) => { const far = Math.hypot(car.x - pose.x, car.z - pose.z) > 900;   // (back from the far end: all still there)
      history.length = 0; place(pose); if (far && mode === 'drive') getReady(true); },
    readying: () => readyOn > 0, wood: (kind, level) => audio.wood?.(kind, level),
    beep: (kind) => audio.beep?.(kind),
    // a finished run goes to the server like a lap does (Martin 23 Nov: "the server side of this track, keeping
    // the lap times etc from now on"): the same queue, ticket and board, under the track 'raadi'
    onJump: () => { tyrePending = { k: 'gravel', t: performance.now() }; },
    // (the start circle takes the car only while it is plainly being driven: not from the garage, a replay or a race)
    free: () => mode === 'drive' && !watch?.active && !raceMode?.holding && !raceMode?.ghost,
    oldTracks: params.get('tracks') === 'old',
    rec: createRecorder(mp.pose),
    // (the green light and the finish are told to the server as they happen: it times the run itself, as it does a lap)
    onSplit: (t, rec, fin) => mp.lapTell(fin ? 'f' : 'c', t * 1000, rec != null ? rec * 1000 : null),
    onRun: (k, run, info) => {
      if (k === 'start') { mp.lapMark('s'); mp.lapTell('s', 0, null, 1); timedOn('raadi'); }
      if (k === 'cancel') mp.lapTell('x');
      if (k === 'finish') { timedOn('raadi'); mp.lapMark('f', run.ms - (run.pen || 0) * 1000); mp.submitLap({ ...run, track: 'raadi' }, info?.trace); if (info?.record) audio.chime?.('lapRecord'); }
      // (the stage's own counts on /stats, Martin at the launch 26 Nov: "Make sure stats start coming through")
      stats.stage(k, k === 'finish' ? run : info?.why);
    },
    online: () => !!mp.board?.raadi,
    // (the split times of the car's fastest run with them, for the ME / BEST deltas at the stage's split lines)
    refFor: (id, cp) => mp.refFor(id, cp, 'raadi'),
    bestFor: (id) => {
      const net = mp.bestFor(id, 'raadi'), own = stage.best(id).car, mine = own && { ms: own.ms, name: mp.name };
      return net && (!mine || net.ms <= mine.ms) ? net : mine;
    },
  });
  // (a challenge from another city's strip taken: as the city button does, the road blurs over and the new page wakes on the
  // strip's line, Martin 4 Dec 2026: "show here also the fadeout last screen not the main loader ... spawn directly to the line")
  const goDragCall = (city, k) => { raceMode?.out('map'); stage?.teleported(); offTo(city, 'drag', DRAG_CARDS[city]?.name || '', false, k); };
  if (DRAG) drag = createDrag({
    makeStrip: createDragStrip, makeWear: createDragWear, world, scene, mp,
    // (each run's drive to the server, for the launches' tyre marks at Ülenurme: src/race/laplines.js DRAG_HOUR)
    rec: createRecorder(mp.pose), sendLine: TARTU ? (tr, id, lane, r) => mp.sendDragLine(tr, id, lane, r) : null, canDrive: true, touch: isTouch, phone: isTouch || !!xlow, shadows: !isTouch, toast: (t, ms, o) => hud.toast(t, ms, o), wasd: () => input.wasd,
    place: (pose) => { const far = Math.hypot(car.x - pose.x, car.z - pose.z) > 900;   // (back from the far end: all still there)
      history.length = 0; place(pose); if (far && mode === 'drive') getReady(true); },
    free: () => mode === 'drive' && !watch?.active && !raceMode?.holding && !raceMode?.ghost && !stageBusy(),
    // (GETTING READY over: the lane is taken only then, so a race does not start while the place still loads)
    ready: () => !readyOn,
    inp: () => inpNow(),
    lost: () => lostMs,
    beep: (kind) => audio.beep?.(kind),
    // (a cone knocked flying: the hollow plastic bonk)
    knock: (level) => audio.rubber?.('bounce', level),
    // (in the garage as our race of two is made: the lane is kept, and DRIVE goes onto it)
    inGarage: () => mode === 'menu',
    // (a challenge taken: onto lane l's line from anywhere, out of whatever else first)
    goStrip: (l) => goDrag(l),
    // (REPLAY on the result banner or the timeslip: the action replay of the run, src/race/dragreplay.js)
    onReplay: () => watchDragReplay(),
    leaveReplay: () => { if (dragRp && watch?.active) watch.stop(); },
    replaying: () => !!dragRp && !!watch?.active,
    // (the other cities' drivers for CHALLENGE on the line: names and cars, from the city buttons' answers; a list
    // a city heard from; OTHERS has the Finnish ones where FIN_FLAG is on)
    others: () => (TLN_FLAG ? board?.others() || [] : []),
    goAway: goDragCall,
  });
  // the Anderson's banner on the strip's start arch opens the taproom's site, its taps counted as its own (src/race/dragad.js)
  if (drag && bindDragBanner) bindDragBanner(() => drag.strip.banner, camera, canvas, (url) => (adViews ? adViews.open('da', url) : window.open(url, '_blank', 'noopener')));
  if (DRAG_CALL) dragCall = createDragCall({ mp, toast: (t, ms) => hud.toast(t, ms), free: () => mode === 'drive' && !watch?.active && !raceMode?.holding && !raceMode?.ghost && !stageBusy(),
    go: goDragCall });
  // (come over after a yes to a challenge: on the line under the blur, our lane said only once the challenge has its answer)
  if (drag && dchKey) drag.expectCall(12000);
  // (desktop only: Martin 3 Dec 2026, "mobile does not need it")
  if (drag && !isTouch) {
    dragLive = createDragLive({ mp, cars: CARS, mark: DRAG_MARK, finish: DRAG_FRAME.at(DRAG_FINISH, 0), place: DRAG_COURSE.name, mine: () => (mode === 'drive' ? car : null),
      // (RACE on a driver waiting: onto the other line of their pair, out of whatever else first; the big map closes)
      onRace: (id) => { if (mode !== 'drive') return; if (bigmap?.isOpen) closeMap(); drag.raceWith(id); },
      onWatch: (id) => { if (mode !== 'drive' || id === mp.id) return; if (bigmap?.isOpen) closeMap(); watch?.start(id); },
      // (the strip's best ET as the board has it, ms: a run under it glows as a new STRIP BEST)
      record: () => { const l = mp.board?.drag?.allTime || []; return l.length ? Math.min(...l.map((r) => r.ms)) : null; } });
    dragLive.pairs = () => drag.pairs;
  }
  // (and on phones where the strip's own boards read it: Malmi's, under its gate)
  if (drag && (!isTouch || drag.strip.boards)) dragHist = createDragHist({ cars: CARS, me: () => mp.name, onWatch: watch ? (e) => watchDragHist(e) : null });
  drag?.strip.boards?.(dragHist);
  if (stage || TLN_FLAG) {
    // short buttons to either circuit's start, straight from the driving screen
    const tp = document.createElement('div');
    tp.id = 'trackpills';
    const vanaPill = VANAMOISA && (!RX_PRACTICE || params.get('vanamoisa') === '1');      // (no button to it while it is a practice track, but with ?vanamoisa=1: Martin, 2 Jan 2027, "It should not be promoted yet")
    if (vanaPill && drag) tp.className = 'four';      // (Tartu's four tracks: a phone's MAJORAADI and a computer's ÜLENURME by their mark alone, or the row runs under the lap clock)
    // each with its circuit's outline before the name, from the lap's and the stage's own lines (Martin 26 Nov: "a
    // minioutline of the track and stage as an icon before the text"): the lists' marks (trackpick.js), drawn in
    // the button's cyan, left out of what a screen reader says (the name follows)
    const mark = (id) => TRACK_ICON[id].replace(/ role="img" aria-label="[^"]*"><title>[^<]*<\/title>/, ' aria-hidden="true">');
    tp.innerHTML = PARNU ? `<button data-act="track-toome" title="Audru circuit, the pit straight">${mark('toome')}<span>AUDRU CIRCUIT</span></button><button data-act="track-rx" title="Audru rallycross, on the start corridor's line (H there: back on it)">${mark('rx')}<span class="lg">RALLYCROSS</span><span class="sm">RX</span></button>`
      // (Martin 14 Dec 2026: "lets kall the mnain circuit just KART and the graverl one SUPERMOTO")
      : RAPLA ? `<button data-act="track-toome" title="Rapla kart track, on the grid">${mark('toome')}<span>KART</span></button><button data-act="track-rx" title="Rapla supermoto gravel lap, from the start spot by the bridge's far foot">${mark('rx')}<span class="lg">SUPERMOTO</span><span class="sm">SM</span></button>`
      : RIGA ? `<button data-act="track-toome" title="Biķernieki circuit, at the gate before its last bend">${mark('toome')}<span>BIKERNIEKI</span></button><button data-act="track-drift" title="Biķernieki drift course, at the gate before its score line (H there: back at it)">${DRIFT_ICON.replace(/ role="img" aria-label="[^"]*"><title>[^<]*<\/title>/, ' aria-hidden="true">')}<span>DRIFT</span></button><button data-act="track-rx" title="Biķernieki rallycross, before the start line (H there: back on it)">${mark('rx')}<span class="lg">RALLYCROSS</span><span class="sm">RX</span></button><button data-act="track-speed" title="Biķernieki speedway oval, before its start gate (H there: back on it)">${mark('speed')}<span>SPEEDWAY</span></button>`
      : HEL ? `<button data-act="track-toome" title="Helsinki Thunder street circuit, on the start straight">${mark('toome')}<span>HELSINKI THUNDER</span></button>${VANTAA && !RX_PRACTICE ? `<button data-act="track-rx" title="Vantaa kart track, before the start line (H there: back on it)">${mark('rx')}<span class="lg">VANTAA KART</span><span class="sm">VANTAA</span></button>` : ''}${drag ? `<button data-act="track-drag" title="Drag strip at Malmi, an eighth of a mile (H there: back on the line)">${DRAG_MARK}<span class="lg">MALMI DRAG</span><span class="sm">DRAG</span></button>` : ''}`
      : HML ? `<button data-act="track-toome" title="Ahvenisto circuit, on the main straight">${mark('toome')}<span>AHVENISTO</span></button><button data-act="track-drift" title="Ahvenisto drift layout, in its start box on the main straight (H there: back in it)">${DRIFT_ICON.replace(/ role="img" aria-label="[^"]*"><title>[^<]*<\/title>/, ' aria-hidden="true">')}<span>DRIFT</span></button><button data-act="track-rx" title="Ahvenisto rallycross, on the main straight before the line (H there: back on it)">${mark('rx')}<span class="lg">RALLYCROSS</span><span class="sm">RX</span></button>`
      : TALLINN ? `<button data-act="track-toome" title="Pirita-Kose lap start">${mark('toome')}<span>PIRITA-KOSE</span></button><button data-act="track-velo" title="Pirita velodrome, on its back straight">${mark('velo')}<span>VELODROME</span></button>${TAPA ? `<button data-act="track-rx" title="Tapa autocross, on the start straight (H there: back on it)">${mark('rx')}<span>TAPA</span></button>` : ''}`
      // (the drag strip first, as ÜLENURME with its two lanes, between the TALLINN pill and Toomemägi: Martin 2 Dec 2026)
      : `${drag ? `<button data-act="track-drag" title="Drag strip at Ülenurme (H there: back on the line)">${DRAG_MARK}<span>ÜLENURME</span></button>` : ''}<button data-act="track-toome" title="Toomemägi lap start">${mark('toome')}<span>TOOMEMÄGI</span></button>${stage ? `<button data-act="track-raadi" title="Majoraadi rally stage start">${mark('raadi')}<span>MAJORAADI</span></button>` : ''}${vanaPill ? `<button data-act="track-rx" title="Vanamõisa ringrada, before the start line (H there: back on it)">${mark('rx')}<span>VANAMÕISA</span></button>` : ''}`;
    // (with ?tln=1, the other city a tap away, Martin 28 Nov: "push a button and go from one to another": the page
    // loads again in that city's world and server room, src/city.js goCity) (first in the row, Martin 1 Dec 2026)
    // (a button for each other city: two since Pärnu, ?audru=1)
    if (TLN_FLAG) {
      const cityBtn = (c) => `<button data-act="city" data-city="${c}" class="city" title="Drive in ${TITLE[c]} (its own map, lap board and races)"><span>${NAMES[c]}<i data-n="${c}"></i></span></button>`;
      // (by country once two countries have cities, ?fin=1: this country's other cities and a flag for each other
      // country, which shows that country's cities in the row instead, with this country's flag to come back by; Martin
      // 20 Dec 2026, of the garage: "switching countries then should show the cities on nearly their usual spot")
      const lands = [...new Set([CITY, ...OTHERS].map(countryOf))];
      const flagBtn = (k) => `<button data-act="land" data-land="${k}" class="city land" title="Cities in ${COUNTRY_TITLE[k]}"><i class="gflag ${k}"></i><span>${COUNTRY_NAMES[k]}</span></button>`;
      const rowOf = (land) => OTHERS.filter((c) => countryOf(c) === land).map(cityBtn).join('') + lands.filter((k) => k !== land).map(flagBtn).join('');
      // (a phone's, ?fin=1: all countries' flags on it, one of them open with its cities, src/citybar.js)
      const bar = CITY_BAR && isTouch && lands.length > 1;
      cityRow = lands.length < 2 ? null : bar ? (land) => landLine(land, cityBtn) : rowOf;
      const cities = cityRow ? cityRow(bar ? firstLand() : countryOf(CITY)) : OTHERS.map(cityBtn).join('');
      if (CITY_BAR && cityRow) tp.classList.add(bar ? 'lands' : 'tight');
      // (two other cities: their buttons as a row of their own under the tracks', Martin 9 Dec 2026 "Cities as separate
      // row?": with a third city's button in the one row it ran under the lap clock's lines on phones and over NO LAP
      // YET on a computer narrower than 1450 px. One other city: first in the tracks' row, as since 1 Dec.)
      if (OTHERS.length > 1 || cityRow) { tp.innerHTML = `<div class="trow">${tp.innerHTML}</div><div class="crow">${cities}</div>`; tp.classList.add('rows'); }
      else tp.insertAdjacentHTML('afterbegin', cities);
    }
    $('#hud').appendChild(tp);
  }
  board = createBoard({ mp, race, cars: CARS, order: CAR_ORDER, stage, velo, rx: RX_PRACTICE ? null : rx, speed: speedLap?.lap, onTrack: () => { trackPicked = true; layoutMenu(); }, onAway: () => layoutMenu(), onWatch: watch ? watchReplay : null, carNow: () => carId, drag, dragHist,
    // (the other cities' last drag races on their strips' tabs seen from this one, desktops: src/race/draghist.js)
    dragHistAway: params.get('drag') !== '0' && TLN_FLAG && !isTouch ? Object.fromEntries(OTHERS.filter((c) => DRAG_CARDS[c]).map((c) => [c, createDragHist({ cars: CARS, me: () => mp.name, city: c })])) : {},
    nearTrack: boardTrack, driftRuns: () => driftRuns?.runs || [], onOtherRec: (city, rec) => recNote.see(city, rec) });
  // the longest jumps off the ERM's roof, by the roof (src/world/ermboard.js)
  jumpBoard = TARTU ? createJumpBoard({ mp, touch: isTouch, onWatch: watch ? watchReplay : null }) : null;
  // (where the board's longest jump came down: a pastel ring on the ground there, src/world/ermmark.js)
  ermMark = TARTU ? createErmMark({ scene, world, mp, warm: warmer }) : null;
  // the TV tower terrace's best laps, on the terrace (src/world/tln/towerboard.js)
  towerBoard = teletorn ? createTowerBoard({ mp, cars: CARS, touch: isTouch, onWatch: watch ? watchReplay : null }) : null;
  {
    // the garage's tyre choice, left of the driver's name (the right side has LAP TIMES and CONTROLS)
    const drv = $('#driver'), left = document.createElement('div');
    left.id = 'menuleft';
    drv?.replaceWith(left);
    left.append(tyreBtn);
    if (drv) left.append(drv);
  }
  showTyres();
  raceMode = createRaceMode({
    // (Riga's races: one lap of Biķernieki's rallycross; Martin, 27 Dec 2026: "shift the race part of bikernieki to this smaller track")
    ...(RIGA ? { course: BIKRX_LAP, laps: BIKRX_LAPS, lapBox: 'rxlap' } : {}),
    mp, track: RIGA ? createTrack(BIKRX_LAP) : race.track, cars: CARS, isTouch, toast: (t, ms) => hud.toast(t, ms), chime: (k) => audio.chime?.(k), fanfare: (rec) => audio.fanfare?.(rec),
    // (put on Toomemägi's grid from the Raadi stage: the circuit's road tyres, as the TOOMEMÄGI button would)
    // (and onto the Audru circuit's grid from the rallycross, whose button puts gravel tyres on, 8 Dec 2026)
    place: (pose) => { const from = atRaadi() || (tyres === 'gravel' && rxBack()); place(pose); if (from && !atRaadi()) tyrePending = { k: 'road', t: performance.now() };
      // (onto the velodrome's grid before it was built: put there again once its banking is under the car)
      if (velo && raceMode?.view()?.trk === 'velo') { veloGridRedo = !velodroom?.info().built; if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() }; } },
    isDriving: () => mode === 'drive',
    halo: (on) => race.finishHalo(on),
    // on a Raadi time attack: not pulled into a race or counted in its vote, only offered a small JOIN
    busy: stageBusy, unbusy: () => { stage?.cancel('STAGE LEFT FOR THE RACE'); mp.setDriving(true); },
    // (somebody else on a stage run, by what their car last sent: the server does not count them for the vote either)
    staged: (id) => { const p = mp.poseOf(id); return !!p && !!(p[20] & 8) && Math.hypot(p[0] - 2660, p[1] - 470) < 600; },
    // (a car with thrusters does not race: Martin 26 Nov, "do not allow the tesla to take part in races". It
    // laps on its own, without BOOST and FLIP once the lap is on: ctl.flipOff and ctl.boostOff below)
    // (nor a bus on Tallinn's velodrome, Martin 3 Dec 2026: "roadster and bus not allowed on velodroom race")
    noRace: () => !!car.spec.thrusters || (TALLINN && (car.spec.halfLen ?? 0) > 4),
    // ...but it may vote and join: it races in the last car driven before it (raceCar), swapped into on the grid
    swapTo: raceCar, swapCar: (id) => { setCar(id, true); return car; },
    // (a name in the race list follows that car, like the online list)
    onWatch: (id) => watch?.start(id), watching: () => watch?.id || null,
    // (on a stage run or the drag strip's line: the list of a race one is not racing in stays tucked into its chip)
    elsewhere: () => stageBusy() || !!drag?.busy,
    vrace: VRACE, veloCity: TALLINN, loop: TALLINN ? createPenaltyLoop({ scene, warm: warmer }) : null,
  });
  // (the lap's line is put together once: its 2,400 points were walked again each time the small map was
  // drawn, sixteen times a second)
  let lapLine = null;
  const strokeLap = (ctx) => {
    if (!lapLine) { lapLine = new Path2D(); race.track.P.forEach(([x, z], i) => (i ? lapLine.lineTo(x, z) : lapLine.moveTo(x, z))); lapLine.closePath();
      // (and the gravel one may turn off onto: Ahvenisto's rallycross, on no road of the map)
      if (HML) for (const [a, b] of AHVRX_RX.RX.gravel) for (let i = a; i <= b; i += 3) { const [x, z] = AHVRX_RX.P[i]; if (i > a) lapLine.lineTo(x, z); else lapLine.moveTo(x, z); }
      if (RIGA) { BIKRX_LAP.pts.forEach(([x, z], i) => (i ? lapLine.lineTo(x, z) : lapLine.moveTo(x, z))); lapLine.closePath(); } }
    ctx.stroke(lapLine);
  };
  // the Raadi stage's roads from its start to its finish, in neon orange on both maps (Martin 23 Nov: "On the
  // map (any view) highlight the rallye stage roads aswell, make it neon orange")
  let stageLine = null;
  const strokeStage = (ctx, alpha, width) => {
    if (!stage) return;
    if (!stageLine) { const d = stage.data; stageLine = new Path2D(); for (let i = d.start; i <= d.finish; i++) { const [x, z] = d.pts[i]; if (i > d.start) stageLine.lineTo(x, z); else stageLine.moveTo(x, z); } }
    ctx.strokeStyle = `rgba(255,128,20,${alpha})`; ctx.lineWidth = width; ctx.lineJoin = 'round';
    ctx.stroke(stageLine);
  };
  // Tapa's autocross on both maps, a course no road of the map shows (Martin 24 Dec 2026, of a small map empty but for the
  // access road: "in tapa let the minimap show the track, so it is better to learn where to steer"): the lap's own pink round
  // a pale line, the start straight that joins it, arrowheads the way it goes, the line white. Shapes made once.
  // (and Vantaa's kart track, whose line is no road of the map either: no start straight of its own to join)
  let farShape = null;
  const strokeFar = (ctx, wide, core, arrow) => {
    if (!RX_FAR || (VANAMOISA && RX_PRACTICE)) return;       // (the Vanamõisa ringrada is on neither map while it is a practice track)
    if (!farShape) {
      const { P, N, WL, WR, NX, NZ, FINISH_I, RX } = RX_RULES, ring = new Path2D(), way = new Path2D(), join = new Path2D(), line = new Path2D();
      for (let i = 0; i < N; i += 3) { if (i) ring.lineTo(P[i][0], P[i][1]); else ring.moveTo(P[i][0], P[i][1]); }
      ring.closePath();
      if (TAPA) { RX.corridor.pts.forEach(([x, z], i) => (i ? join.lineTo(x, z) : join.moveTo(x, z))); join.lineTo(P[104][0], P[104][1]); }
      for (let k = 0, i = FINISH_I + 30; k < Math.floor((N - 30) / 60); k++, i += 60) {
        const j = i % N, [x, z] = P[j], fx = -NZ[j], fz = NX[j];       // (NX, NZ to the left: ahead is that turned back)
        way.moveTo(x + fx * 7, z + fz * 7); way.lineTo(x - fx * 5 + NX[j] * 7, z - fz * 5 + NZ[j] * 7); way.lineTo(x - fx * 2, z - fz * 2); way.lineTo(x - fx * 5 - NX[j] * 7, z - fz * 5 - NZ[j] * 7); way.closePath();
      }
      const f = FINISH_I, l = WL[f] + 4, r = WR[f] + 4;
      line.moveTo(P[f][0] + NX[f] * l, P[f][1] + NZ[f] * l); line.lineTo(P[f][0] - NX[f] * r, P[f][1] - NZ[f] * r);
      farShape = { ring, way, join, line };
    }
    ctx.lineJoin = 'round'; ctx.lineCap = 'butt';
    ctx.strokeStyle = 'rgba(255,43,214,.62)'; ctx.lineWidth = wide;
    ctx.stroke(farShape.join); ctx.stroke(farShape.ring);
    ctx.strokeStyle = 'rgba(255,225,245,.95)'; ctx.lineWidth = core;
    ctx.stroke(farShape.join); ctx.stroke(farShape.ring);
    if (arrow) { ctx.fillStyle = '#fff'; ctx.strokeStyle = 'rgba(120,10,120,.9)'; ctx.lineWidth = 1.6; ctx.stroke(farShape.way); ctx.fill(farShape.way); }
    ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(3, core * 0.8);
    ctx.stroke(farShape.line);
  };
  // (the town past the portal: the line, and each side's name along the road on its own side of it)
  const portalOnMap = (ctx, mark, k) => mark(PORTAL.at.x, PORTAL.at.z, () => {
    const { yaw } = PORTAL.at, half = Math.max(16, 50 * k);
    ctx.save(); ctx.rotate(yaw); portalLine(ctx, half, 2.4); ctx.restore();
    ctx.font = '800 11px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.lineWidth = 3.5; ctx.strokeStyle = '#160735';
    const say = (text, x, y, c) => { ctx.strokeText(text, x, y); ctx.fillStyle = c; ctx.fillText(text, x, y); };
    say('PORTAL', Math.cos(yaw) * -(half + 30), Math.sin(yaw) * -(half + 12), '#fff');
    if (k > 0.12) PORTAL.names.forEach((n, i) => { const d = i ? -34 : 34; say(n, Math.sin(yaw) * d, -Math.cos(yaw) * d - 12, i ? '#8ff6ff' : '#ff8fe6'); });
  });
  hud.setOverlay((ctx, scale, car) => {
    ctx.strokeStyle = 'rgba(255,43,214,.5)'; ctx.lineWidth = 16;
    strokeLap(ctx);
    strokeStage(ctx, 0.62, 14);
    if (RX_FAR && rxBox(car.x, car.z, 320)) strokeFar(ctx, VANTAA ? 9 : 14, VANTAA ? 3.5 : 5, true);
    if (speedLap && speedLap.away(car.x, car.z) < 320) speedLap.stroke(ctx, 11, 4, true);
    if (PORTAL && Math.abs(PORTAL.at.x - car.x) < 450 && Math.abs(PORTAL.at.z - car.z) < 450) {
      ctx.save(); ctx.translate(PORTAL.at.x, PORTAL.at.z); ctx.rotate(PORTAL.at.yaw); portalLine(ctx, 42, 4); ctx.restore();
    }
    // other players: arrows pointing the way they drive; anyone outside the minimap
    // gets a pointer on its rim showing which way they are from us
    // (spectating, the map is centred on the watched car, and our own parked car is a yellow arrow too)
    mapHits.length = 0;
    const own = ownCar();
    const players = mp.players().filter((p) => p.id !== watch?.id), rim = new Map();
    if (watch?.view || drone?.flying) players.push({ id: null, x: own.x, z: own.z, yaw: own.yaw, colour: '#ffd45e' });
    if (!players.length) return;
    const m = ctx.getTransform(), R = ctx.canvas.width / 2;
    const me = m.transformPoint(new DOMPoint(car.x, car.z));
    // those we gave a thumbs up today pulse slowly (Martin, 29 Nov: "so you can see where they are"): a soft glow
    // of their colour swells under the arrow and the arrow grows a little, once in PULSE_S
    const pu = 0.5 - 0.5 * Math.cos((performance.now() / 1000) * (2 * Math.PI / PULSE_S));
    ctx.save();
    ctx.resetTransform();
    for (const p of players) {
      const q = m.transformPoint(new DOMPoint(p.x, p.z));
      const ex = q.x - R, ey = q.y - R;
      const lk = !!p.id && mp.liked(p.id);
      if (ex * ex + ey * ey < (R - 7) * (R - 7)) {
        ctx.save(); ctx.translate(q.x, q.y);
        if (lk) likedGlow(ctx, p.colour, pu, 12 + 16 * pu);
        ctx.rotate(p.yaw - car.yaw);
        playerArrow(ctx, lk ? 1 + 0.35 * pu : 1, p.colour); ctx.restore();
        mapHits.push({ x: q.x, y: q.y, id: p.id });
        continue;
      }
      // where the line from our car towards them crosses a circle just inside the rim
      const dx = q.x - me.x, dy = q.y - me.y, L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
      const ox = me.x - R, oy = me.y - R, rr = R - 26;      // (pointers made bigger, Martin 2026-11-17)
      const b = ox * ux + oy * uy, t = -b + Math.sqrt(Math.max(0, b * b - (ox * ox + oy * oy - rr * rr)));
      mapHits.push({ x: me.x + ux * t, y: me.y + uy * t, id: p.id });
      // (into one shape per colour, drawn with its glow after the loop: with 55 online each pointer's own blurred
      // glow was 55 blurs twelve times a second; now at most one per colour)
      const cx = me.x + ux * t, cy = me.y + uy * t, rx = -uy, ry = ux;    // (the pointer's own up is (ux, uy))
      // (a liked player's pointer: its own shape, grown with the pulse, its glow drawn here; there are few of them)
      const k = lk ? 1 + 0.3 * pu : 1;
      const pt = (a, b) => [cx + k * (a * rx + b * ux), cy + k * (a * ry + b * uy)];
      if (lk) likedGlow(ctx, p.colour, pu, 18 + 16 * pu, cx, cy);
      const path = rim.get(p.colour) || rim.set(p.colour, new Path2D()).get(p.colour);
      path.moveTo(...pt(0, 22)); path.lineTo(...pt(17, -11)); path.lineTo(...pt(-17, -11)); path.closePath();
    }
    for (const [colour, path] of rim) {
      ctx.fillStyle = colour; ctx.strokeStyle = '#160735'; ctx.lineWidth = 2.5;
      ctx.shadowColor = colour; ctx.shadowBlur = 8;
      ctx.stroke(path); ctx.fill(path);
    }
    rim.clear();
    ctx.restore();
  });
  // desktop: a click on a player's arrow on the minimap (or the pointer on its rim) watches that car; on
  // your own yellow one, back to your car; anywhere else it opens the city map as before
  if (watch && !isTouch) $('#minimap').addEventListener('click', (e) => {
    if (mode !== 'drive' || !mapHits.length) return;
    const c = e.currentTarget, r = c.getBoundingClientRect(), k = c.width / r.width;
    const x = (e.clientX - r.left) * k, y = (e.clientY - r.top) * k;
    let best = null, bd = 34 * 34;
    for (const h of mapHits) { const d = (h.x - x) ** 2 + (h.y - y) ** 2; if (d < bd) { bd = d; best = h; } }
    if (!best) return;
    e.stopPropagation();
    if (best.id) watch.start(best.id); else watch.stop();
  });
  SPOTS = PARNU ? parnuSpots({ audru: circuitPose || startPose }) : RAPLA ? raplaSpots({ kart: circuitPose || startPose }) : RIGA ? rigaSpots({ lap: circuitPose || startPose, rx: rxSpawn(), oval: speedLap?.spawnPose() }) : HEL ? helsinkiSpots({ lap: circuitPose || startPose, kart: VANTAA ? rxSpawn() : null }) : HML ? ahvenistoSpots({ lap: circuitPose || startPose }) : TALLINN ? (TAPA ? [...TLN_SPOTS, TAPA_SPOT, ...townSpots()] : TLN_SPOTS) : tartuSpots({ toome: startPose, raadi: stage?.start || null, rx: VANAMOISA && !RX_PRACTICE ? rxSpawn() : null, drag: drag ? (([x, z]) => ({ x, z, to: DRAG_FRAME.at(60, 0) }))(DRAG_FRAME.at(-6, 0)) : null, more: townSpots() });
  bigmap = createBigMap(world, {
    onPick: dropAt, onClose: closeMap,
    spots: SPOTS, onSpot: (s) => dropAt(s.x, s.z, s),     // the named spots (src/world/tln/spots.js, src/world/spots.js, src/world/prn/spots.js)
    drawUnder: (ctx, k) => { ctx.strokeStyle = 'rgba(255,43,214,.6)'; ctx.lineWidth = Math.max(5, 3 / k); strokeLap(ctx); strokeStage(ctx, 0.72, Math.max(5, 3 / k)); strokeFar(ctx, Math.max(9, 4 / k), Math.max(3, 1.5 / k), k > 0.7); speedLap?.stroke(ctx, Math.max(9, 4 / k), Math.max(3, 1.5 / k), k > 0.7); },
    drawOver: (ctx, mark, k) => {
      if (PORTAL) portalOnMap(ctx, mark, k);
      const st = race.track.P[0], tg = race.track.tan[0];
      mark(st[0], st[1], () => {
        ctx.rotate(Math.atan2(tg[1], tg[0]));
        ctx.fillStyle = '#fff'; ctx.fillRect(-2, -11, 4, 22);
      });
      ctx.font = '700 12px system-ui, sans-serif'; ctx.textAlign = 'center';
      for (const p of mp.players()) mark(p.x, p.z, () => {
        ctx.lineWidth = 3; ctx.strokeStyle = '#160735'; ctx.strokeText(p.name, 0, -17); ctx.fillStyle = '#fff'; ctx.fillText(p.name, 0, -17);
        ctx.rotate(p.yaw);
        playerArrow(ctx, 1, p.colour);
      });
    },
  });
  if (params.get('photos') === '1') {     // street photo projection: an experiment, off unless asked for
    photos = createStreetPhotos(renderer, world);
    photos.load();
    scene.traverse((o) => { if (o.isLight) o.layers.enable(1); });
  }
  setCar(carId);
  if (resume?.pose) place(resume.pose, true);       // (back where the car was before the graphics were lost)
  camYaw = car.yaw; camSnap = true; droneYaw = car.yaw; droneDir.set(Math.sin(car.yaw), -Math.cos(car.yaw));
  buildMenu();
  barTo(86, 88, 2);
  terrain.update(new THREE.Vector3(car.x, 0, car.z));
  shrinker?.scan(scene);
  // Come from the other city's garage or its city button (?go=1, offTo below): straight onto the road, phones too.
  // A browser gives a new page sound (and a phone full screen) only from a key, click or tap on it: they start with
  // the first one.
  const arriving = params.has('go') && params.has('drive') && !tabAside;
  arrival = arriving;
  if (arriving) {
    awayReplay();
    const u = new URL(location.href);
    u.searchParams.delete('go'); u.searchParams.delete('drive'); u.searchParams.delete('track'); u.searchParams.delete('at');
    window.history.replaceState(null, '', u);                // (a refresh opens this city's garage, not the loading again)
  }
  $('#menu').classList.remove('hidden');
  mode = 'menu'; menuT = performance.now();
  window.__gameUp = true; $('#retrybtn')?.remove();          // (index.html's start watch: up after all, its TRY AGAIN goes)
  // (a tab left open across a deploy loads the new build after 5 minutes untouched in the garage: src/fresh.js)
  watchFresh({ idle: () => mode === 'menu' && !raceMode?.holding && !raceMode?.ghost && !board?.open && !$('#cityfade'), since: () => idlePark.here,
    quiet: params.has('freshq') ? +params.get('freshq') * 1000 : undefined, onStale: () => stats.count('newBuild') });
  stats.ready();
  // (come by the city button: the blurred last frame of the city left is still up, index.html)
  const fade = arriving && $('#cityfade');
  if (fade) { cityWake(fade); return; }
  // (come from the garage: its copy is still up, index.html. The drive starts under the copy, which stays for a
  // moment more while the first frames, the camera's swing behind the car and the ground's sharp squares come. A
  // phone too: it used to stop on DRIVE again, Martin 1 Dec 2026 "when changing rooms in garage the second drive
  // button click should be avoided"; its sound and full screen come with its first touch, below)
  const ghost = arriving && $('#ghost');
  if (ghost) {
    window.__ghostDone = true;
    arriveReveal(ghost);
  }
  if (arriving) {
    if (ghost) $('#loading').classList.add('hidden');   // (under the copy; its DRIVE is the bar now)
    else finishBar();
    startDriving(true);
    // (straight behind the car, as by the city button (cityWake): the glide in from the menu's view began wherever
    // the camera stood, often hundreds of metres off, and was still sweeping across town when the copy went, 43 m a
    // frame; Martin, 16 Dec 2026: "check also what happens when switching towns")
    if (mode === 'drive' && !flyIn) { camSwoop = 0; camSnap = true; }
    soundOnFirstTouch();
  } else if (params.has('drive') && !tabAside) { finishBar(); startDriving(); }
  else settleBehindBar();
}

// The garage shows only once what the start builds is built (Martin, 16 Dec 2026: "if i open the game i would like
// that if the garage is opened, then i can use the buttons right away. load more if necessary behind the game loading
// bar"). While nobody drives a queued job runs at once to its end, so the map squares round the car, their house
// fronts and signs, the places near the start and the first drawing's shader programs all came in the garage's first
// seconds, the page busy for 0.1 to 2.4 s at a time and no button answering (6 s of it in the first 7 s on this
// machine, Tartu). The frames go on under the loading screen meanwhile, as they would under the garage, and the
// garage comes when nothing is queued, loading or held by the warmer and ten frames in a row were even (none over
// twice their middle one, 80 ms allowed: a software drawing's frames are long all the time), or after 15 s whatever
// is left. A press of DRIVE's key meanwhile ends the wait (startDriving). `?settle=0` the garage at once, as before.
let settling = null;

// Come from the garage of another town (Martin, 16 Dec 2026: "some time before the end the cars exhaust sound can be
// heard while still seeing garage ... the car appears in a way that shows only tires first and then car ... add a fade
// from black when car is opened"). The garage's copy stays up, its DRIVE filling (index.html __bar), until the car's
// body is on it (a scanned body comes after the wheels: `model.ready`), the map under it is there, nothing is held by
// the warmer and three frames have been drawn. Then DRIVE fills to its end, the copy fades to a dark
// screen and the road comes out of it. The sound and the keys wait for that too.
// And until GETTING READY has nothing left (Martin, 29 Dec 2026, with a recording of Riga's garage to the Thunder circuit: "loads the items fairky slowly
// when already on the track ... add a 0.5 safety delay before actually showint the pic"): the copy went after the warmer's first empty moment, and the
// walls, trees and houses came in over the next 5 s of driving. 20 s at most (GETTING READY's own is 15).
function arriveReveal(ghost) {
  const t0 = performance.now(), CAP = 20000, calm = calmFor(), over = capFor(CAP);
  const dark = document.createElement('div');
  dark.id = 'arrivefade';
  document.body.appendChild(dark);
  audio.setBackground?.(true);
  input.enable(false);
  barTo(88, 99, CAP / 1000);                       // (DRIVE's fill creeps on meanwhile, as the loading bar does under settleBehindBar)
  let frames = 0, round = false;
  const look = () => {
    if (!ghost.isConnected && !dark.isConnected) return;
    const now = performance.now();
    let ok = false;
    try { ok = world.ready(car.x, car.z) && !readyOn && !startBusy(); } catch (err) { console.error(err); }      // (a look that fails must not leave the copy up for good: its cap goes on)
    if (ok && !round) { round = true; rounded = false; drawRound(); }      // (the scene round the spot drawn once each way, under the garage's copy: see drawRound)
    frames = ok ? frames + 1 : 0;
    if (!(calm(ok, now) && frames >= 3) && !over(now - t0) && !tabAside) { requestAnimationFrame(look); return; }
    window.__arrived = Math.round(now - t0);
    if (!ok) console.info('garage copy gone at the cap', busyWhat().join(', '));
    barTo(100, 100, 0.25);
    setTimeout(() => {
      ghost.style.transition = 'opacity .3s';
      ghost.style.opacity = '0';
      setTimeout(() => {
        ghost.remove(); document.documentElement.classList.remove('ghosted'); openT = performance.now(); $('#ghostvt')?.remove();
        if (mode === 'drive') input.enable(true); else gmap?.open(CITY, '');
        audio.setBackground?.(document.hidden || tabAside);
        requestAnimationFrame(() => { dark.style.opacity = '0'; setTimeout(() => dark.remove(), 760); });
      }, 320);
    }, 300);
  };
  requestAnimationFrame(look);
}

// The scene round the spot drawn once each way behind the loading bar (Martin, 17 Dec 2026, Tallinn at GRAPHICS HIGH:
// "spawned in tallinn and drove to velodrome, a few stutters", 8 hitches of up to 334 ms in the first 30 s of driving,
// 7 of them "graphics card or browser", then "so to load before the car spawns is always ok behind the loading screen.
// better this than stutters"). The programs are made and first used ahead (src/warm.js), but a graphics card can still
// ready its drawing for each kind of thing the first time it is drawn into each kind of picture (Chrome on a Mac does,
// under Metal: the frame's picture with its edge smoothing, the water's mirror without), and the page cannot see that:
// the frame comes late with the page free. So, once the start has settled, four views round the car into the frame's
// own picture and into the water's mirror (the look round draws all six ways in the garage already). Computers only, a
// few tenths of a second under the bar, nothing shown. `?drawround=0` without.
// Not on an iPhone or a phone under 6 GB (`tightPhone`; the nightly check of 18 Dec 2026): drawn each way, the scene
// round the car went to an iPhone 13's card whole, what it would never have sent facing ahead (its pictures are sent
// ahead only for where the camera may turn: `ahead` in phonetex.js), and its graphics memory at DRIVE was 261 MB where
// it was 195 without (the check's budget 250; car changes 274, the Raadi stage 261). Other phones keep it (the hitches
// of a Xiaomi under the drive bar, #2068).
const ROUND = !isTouch && params.get('drawround') !== '0';
const ROUND_PHONE = isTouch && !tightPhone && params.get('drawround') !== '0';
let rounded = false;
// (four views round the car, a quarter turn apart)
function roundViews(fov) {
  const cams = [];
  for (let i = 0; i < 4; i++) {
    const c = new THREE.PerspectiveCamera(fov, camera.aspect, camera.near, Math.max(camera.far, scene.fog?.far || 0, 400));
    c.position.set(car.x, world.heightAt(car.x, car.z) + 2.2, car.z);
    c.rotation.set(0, car.yaw + i * Math.PI / 2, 0, 'YXZ');
    c.rotateX(-0.12);
    c.updateMatrixWorld(); c.updateProjectionMatrix();
    cams.push(c);
  }
  return cams;
}
function drawRound(phoneToo = false) {
  if (!(ROUND || (phoneToo && ROUND_PHONE)) || rounded || !world.ready(car.x, car.z)) return;
  rounded = true;
  const t0 = performance.now(), cams = roundViews(100);
  const auto = renderer.shadowMap.autoUpdate;
  renderer.shadowMap.autoUpdate = false;      // (the sun's shadow as the garage's frames left it: their programs are made)
  try {
    onePass(scene);
    scene.updateMatrixWorld();
    for (const c of cams) { haze.begin(c, scene.fog); if (look) look.drawOnly(scene, c); else renderer.render(scene, c); }
    if (waterMirror) waterMirror.warm(scene, cams, waterHide, waterAside);
  } catch (err) { console.warn(err); } finally { haze.end(); renderer.shadowMap.autoUpdate = auto; }
  window.__drawRound = Math.round(performance.now() - t0);
  console.info(`drawn round the start behind the bar: ${window.__drawRound} ms`);
}

// A computer's first visit weighed on its graphics card (src/startweigh.js; `?startweigh=0` without): the views above drawn some 12 times
// more with the timer on, a frame's time each, and the level set by what they took. True while it runs, so the bar waits.
const START_WEIGH = !isTouch && gpuTimer.available && params.get('startweigh') !== '0'
  && (params.get('startweigh') === '1' || (!navigator.webdriver && !gpu.software && !/Mac/.test(navigator.userAgent)));
let startW = null, startCams = null;
function startWeigh(now) {
  if (!START_WEIGH || startW?.done || !rounded) return false;
  if (!startW) {
    if (!gfx.fresh || gfx.switching) return false;
    startW = createStartWeigh(); startCams = roundViews(70);
  }
  const v = startW.next(now);
  if (v >= 0 && gpuTimer.begin()) {
    const auto = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    try { haze.begin(startCams[v], scene.fog); if (look) look.render(scene, startCams[v]); else renderer.render(scene, startCams[v]); }
    catch (err) { console.warn(err); } finally { haze.end(); renderer.shadowMap.autoUpdate = auto; gpuTimer.end(CARD_START + v); }
  }
  if (!startW.done) return true;
  startCams = null;
  const at = gfx.level, mp = innerWidth * innerHeight / 1e6, ms = startW.ms, to = fitRung(gfx.levels, mp, ms, at, CHIP);
  if (!(ms > 0)) return false;
  const rate = rateOf(ms, gfx.levels[at], mp);
  stats.chip('w', Math.round(rate * 10) / 10); stats.chip('wn');
  if (to !== at) gfx.seed(to);
  console.info(`the start weighed on the graphics card: ${ms.toFixed(1)} ms a frame at level ${at + 1}, ${rate.toFixed(1)} a megapixel of the plainest${to !== at ? `: level ${to + 1}` : ', which stays'}`);
  return to !== at;
}

function settleBehindBar() {
  const L = $('#loading');
  if (params.get('settle') === '0') { finishBar(); return; }
  // (the Majoraadi stage built here on a computer, not out on Narva mnt as the car comes: stage.prebuild in raadi.js;
  // ?stagebar=0 as before. A phone keeps building it near: its memory has no room for the stage's map squares here)
  if (stage && !isTouch && !xlow && params.get('stagebar') !== '0') stage.prebuild();
  const t0 = performance.now(), CAP = 15000, gaps = [];
  let last = t0;
  L.classList.add('settle');
  barTo(88, 99, CAP / 1000);
  const done = () => { if (!settling) return; settling = null; quiet?.stop('drive'); stage?.settled?.(); drawRound(); window.__settled = Math.round(performance.now() - t0); finishBar(() => L.classList.remove('settle')); };
  settling = done;
  // (what still held it at the cap, for a look in the console: `__settleBusy`)
  const busyNow = () => [jobs.pending > 0 && `jobs ${jobs.labels.slice(0, 4).join(', ')}`, warmer.waiting > 0 && `warmer ${warmer.waiting}`,
    terrain?.pending() > 0 && `ground ${terrain.pending()}`, !world.ready(car.x, car.z) && 'map square', parked?.busy && 'parked cars', stage?.prebuilding && 'majoraadi stage', sceneShaders !== true && 'shaders', firstDraws.waiting > 0 && `first drawings ${firstDraws.waiting}`, still && warmGate && !warmedUp() && 'warm-up frames'].filter(Boolean);
  const look = () => {
    if (!settling) return;
    try {
      const now = performance.now();
      gaps.push(now - last); last = now;
      if (gaps.length > 10) gaps.shift();
      // (and the garage's DRIVE usable at once: every shader of the scene made ready and, where DRIVE would wait for
      // them, the warm-up frames drawn; Martin, 17 Dec 2026: "the garage buttons should only be shown when they can
      // actually be used")
      const busy = jobs.pending > 0 || warmer.waiting > 0 || terrain?.pending() > 0 || !world.ready(car.x, car.z) || parked?.busy || stage?.prebuilding
        || !shadersReady() || (!still && firstDraws.waiting > 0) || (still && warmGate && !warmedUp());
      if (busy) gaps.length = 0;
      const mid = gaps.length ? [...gaps].sort((a, b) => a - b)[gaps.length >> 1] : 0;
      const even = gaps.length >= 10 && Math.max(...gaps) < Math.max(80, 2 * mid);
      if (!even && now - t0 > CAP) { window.__settleBusy = busyNow(); console.info('garage shown at the cap, still', window.__settleBusy); }
      // (the round once the start stands: the frames after it judged again)
      if (even && ROUND && !rounded && now - t0 < CAP) { drawRound(); gaps.length = 0; requestAnimationFrame(look); return; }
      // (a first visit's level by what its card can do: startWeigh, which once begun goes on whatever its frames' gaps are. A new level is
      // a new start to settle)
      if (now - t0 < CAP && (even || (startW && !startW.done)) && startWeigh(now)) { if (startW.done) gaps.length = 0; requestAnimationFrame(look); return; }
      // (and the effect weigh's quiet run, on one visit in three: quietWeigh)
      // (?weigh=quiet: also on a start that never settles, as this machine's software drawing, for the tests)
      if (((even && now - t0 < CAP) || (QUIET_TEST && now - t0 > CAP)) && quietWeigh(now)) { requestAnimationFrame(look); return; }
      if (even || now - t0 > CAP) done(); else requestAnimationFrame(look);
    } catch (err) { console.error(err); done(); }     // (a look that fails must not leave the loading screen up for good)
  };
  requestAnimationFrame(look);
  // (and the cap kept by the clock too: the looks ride on drawn frames, and a page whose frames stopped stood behind
  // its bar for good. A page in the background draws none: its garage is there when it is looked at again)
  const guard = setInterval(() => { if (!settling) { clearInterval(guard); return; } if (quiet?.running && performance.now() - quietT < QUIET_CAP) return; if (performance.now() - t0 > CAP + 3000) { clearInterval(guard); window.__settleBusy = ['no frames']; done(); } }, 1000);
}

// Arrived by the city button (offTo): the blur of the city left stays over the road while the car is put on this
// city's line and the first frames there are drawn (GETTING READY's own rule: the map under the car, the pictures
// on their way to the graphics card, three frames), then it fades away. The car drives off under it, its keys
// held back until then. A browser gives a new page sound (and a phone full screen) only from a key, click or tap on
// that page, so they start with the first one: a phone's used to wait on TAP TO DRIVE over the blur (Martin 1 Dec
// 2026: "the need of clicking drive again, this cannot be avoided?"); now its first touch of the pedals does it.
// (A touch counts for the browser when the finger lifts, pointerup / touchend, not when it lands.)
function cityWake(fade) {
  window.__cityFadeDone = true;
  $('#loading').classList.add('hidden');
  // (its bar creeps on from nine tenths while the car is put on the line, and runs to its end just before the blur
  // goes; Martin, 16 Dec 2026: "a very quick check and transition to 100% just a millisecond before")
  const creep = () => Math.min(0.97, 0.9 + (performance.now() - t0) / 25000);
  fade.set(0.9, '');
  // (the sound waits for the road too, as it does by the garage's DRIVE (arriveReveal); Martin, 17 Dec 2026: "when
  // switching tracks inside game from the pills, the car sound popped up during the loading part end")
  audio.setBackground?.(true);
  let t0 = performance.now(), look = 0;
  const calm = calmFor(), over = capFor(20000);
  const wake = () => {
    clearInterval(look);
    if (warmer.unbuilt > 0 || shadersLeft()) warmer.asideUnbuilt();     // (as driveOpen)
    fade.set(1, '');
    setTimeout(() => {
      if (mode === 'drive') input.enable(true);
      setTimeout(() => audio.setBackground?.(document.hidden || tabAside), 500);   // (once the road shows through the blur's fade)
      document.documentElement.classList.remove('ghosted'); openT = performance.now();
      $('#ghostvt')?.remove();
      fade.out();
    }, 250);
  };
  const watch = () => {
    look = setInterval(() => {
      const now = performance.now();
      if (!fade.isConnected) { clearInterval(look); if (!tabAside) audio.setBackground?.(document.hidden); return; }
      if (mode !== 'drive') {
        // (a phone still making its shaders ready: what DRIVE would say, under the bar)
        if (readyWait) fade.set(creep(), $('#drive b').textContent);
        else if (now - t0 > 3000) { gmap?.open(CITY, ''); wake(); }             // (gone to the garage meanwhile, or the like)
        return;
      }
      fade.set(creep(), '');
      // (come over for a drag challenge: also until its answer has put the car on its lane's line, drag.expectCall)
      const set = !readyOn && !flyIn && drawnSincePlaced >= 3 && world.ready(car.x, car.z) && now - driveT > 900 && !drag?.calling;
      if (calm(set && !startBusy(), now) || over(now - driveT)) wake();
    }, 100);
  };
  const go = () => {
    t0 = performance.now();
    startDriving(true);
    if (mode === 'drive') {
      input.enable(false);                           // (no driving off blind: the keys from when the blur is gone)
      // (straight behind the car, with no flight from the garage's drone: the blur clears onto the car on the line)
      if (flyIn) { flyIn = null; terrain.update(new THREE.Vector3(car.x, 0, car.z)); }
      camSwoop = 0; camSnap = true;
    }
    watch();
  };
  go();
  soundOnFirstTouch();
}
// (a page come from the other city: its sound starts with the first key, click or touch; a phone's full screen too,
// goFull's own listener)
function soundOnFirstTouch() {
  const evs = ['keydown', 'pointerdown', 'pointerup', 'touchend'];
  const sound = () => { audio.start(); if (audio.running) for (const e of evs) removeEventListener(e, sound, true); };
  for (const e of evs) addEventListener(e, sound, true);
}

// another player's car on a map: an arrow in their own colour pointing forward (up), drawn around the origin
// a slow pulse on the minimap under a player we gave a thumbs up today: a soft disc of their colour, its light and
// size following the pulse pu (0..1); no blur, so it costs a gradient fill (main.js, the minimap's overlay)
const PULSE_S = 1.8;
function likedGlow(ctx, colour, pu, r, x = 0, y = 0) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, colour); g.addColorStop(1, /^#[0-9a-f]{6}$/i.test(colour) ? `${colour}00` : 'rgba(0,0,0,0)');
  ctx.globalAlpha = 0.35 + 0.5 * pu;
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  ctx.globalAlpha = 1;
}
function playerArrow(ctx, k, colour = '#2ff3ff') {
  ctx.fillStyle = colour; ctx.strokeStyle = '#160735'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(0, -12 * k); ctx.lineTo(8 * k, 9 * k); ctx.lineTo(0, 4.5 * k); ctx.lineTo(-8 * k, 9 * k); ctx.closePath();
  ctx.stroke(); ctx.fill();
}

// The car being swapped out is freed from the graphics card (its geometry, materials and pictures).
// Each car change used to keep the old car's model there: a few cars tried in the garage on a phone
// added up. Anything it shared with another car is simply uploaded again when that car is drawn.
// What every car on the page wears is not freed (Martin's Xiaomi, 3 Dec 2026, hitches at the velodrome after a car
// change): the cars' shared paint, glass and palette (src/cars/models/kit.js) and the arch liners, nor, with `keepScan`
// (other players' cars of the kind are on the page), the scanned body's model, materials and pictures (glbbody.js).
// Freed, they went to the graphics card again inside the next drawing that showed any car wearing them.
function freeModel(group, keepScan = false) {
  const kept = (x) => !!x && (x.userData.shared || x.userData.onCard || (keepScan && x.userData.glb));    // (onCard: the page holds no copy to send again, glbbody.js)
  group.traverse((o) => {
    if (!o.isMesh) return;
    if (!kept(o.geometry)) o.geometry?.dispose();
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
      if (!m || kept(m)) continue;
      for (const k in m) if (m[k]?.isTexture && !kept(m[k])) m[k].dispose();
      m.dispose();
    }
  });
}
// the car a race is driven in from one that does not race (the Rocket): the last one picked before it
function raceCar() {
  let id = null;
  try { id = localStorage.getItem('kvissuroam.raceCar'); } catch { /* no storage */ }
  return id && CARS[id] && carShown(id) && !CARS[id].thrusters && !(TALLINN && (CARS[id].halfLen ?? 0) > 4) ? id : 'w201';
}
let ownLight = null;
// (the light form while driving: on phones, and on a computer's levels under full effects)
const lightOwn = () => ownLight?.want(mode === 'drive' && (isTouch || CAR_LIGHT === '1' || lowRung()));
function setCar(id, now = false) {
  if (!CARS[id] || !carShown(id)) return;
  carId = id;
  localStorage.setItem('kvissuroam.car', id);
  // (the car a Rocket's or a bus's driver races in: not those; Martin 3 Dec 2026, no bus on the velodrome)
  if (!CARS[id].thrusters && !((CARS[id].halfLen ?? 0) > 4)) try { localStorage.setItem('kvissuroam.raceCar', id); } catch { /* no storage */ }
  // (behind the opening drone flight the car isn't on screen, so picking one only marks it: it is built
  // when DRIVE is pressed, and choosing stays instant. In the garage later it is swapped as you see it.)
  clearTimeout(pickTimer);
  if (mode === 'menu' && model && !now) {
    // (behind the phones' still picture it is built a moment after the last pick, so it is ready for DRIVE;
    // in the garage, with the car in view, once its card has slid into place, so the slide stays smooth)
    if (!intro) pickTimer = setTimeout(() => { if (mode === 'menu' && car.spec.id !== carId) setCar(carId, true); }, still ? 700 : 320);
    layoutMenu();
    return;
  }
  const spec = CARS[id];
  const car0 = car?.spec?.id;                       // (the car left: see freeModel)
  const pose = car ? { x: car.x, z: car.z, yaw: car.yaw, y: car.y } : startPose;
  car = createCar(spec, pose);
  fitBox(car);
  car.tyres = tyres;
  car.fanOff = fansOff && !!spec.fanDown;
  ownLight?.free(); ownLight = null;
  if (model) { dropBonnet(model); scene.remove(model.group); freeModel(model.group, !!carModels?.hasCarModel(car0)); }
  carWet?.reset();                                   // (another car comes clean)
  try {
    model = buildCarModel ? buildCarModel(id) : buildPlaceholder(spec);
  } catch (err) {
    console.warn('Car model failed, using placeholder', err);
    model = buildPlaceholder(spec);
  }
  carAOKind(id); ownCarAO(model);
  car.topH = model.size?.height;                   // (how tall it is, for the other players' cars to come down on it: src/cars/tops.js)
  model.group.rotation.order = 'YXZ';
  model.group.traverse((o) => { o.layers.enable(1); if (o.isMesh) { o.castShadow = true; } });   // layer 1: drawn again over street photos
  { const m = model; lightShadow(m, id, () => model === m);        // (its shadow from a simple shape: src/cars/carshadow.js)
    if (CAR_LIGHT !== '0') ownLight = lightCar(m, id, () => model === m); }      // (and fewer triangles where nobody can tell: src/cars/carlight.js)
  if (mp?.plate) setCarPlate(model, mp.plate);       // our own number plate (typed in the garage, src/race/board.js)
  scene.add(model.group);
  warmer.keep(model.group);
  if (shrinker) { const m = model; m.ready?.then(() => { shrinker.again(m.group); shrinker.scan(m.group); }, () => {}); }   // (a scanned body arrives later, with its own pictures)
  audio.setCar(spec);
  hud.setCar(spec);
  hud.setTyres(tyres);
  mp?.setCar(id);
  raceMode?.out('car');                            // after the lights another car means out of the race
  race?.cancel('LAP CANCELLED');
  // (and every other timed lap: a lap is driven in one car, Martin 16 Dec 2026 "car change during hotlapping everywhere
  // should void the lap"; the laps also look for it themselves, and the room drops the lap's start mark)
  velo?.cancel('LAP CANCELLED');
  rx?.cancel('LAP CANCELLED');
  tower?.lift.lapOff();
  stage?.cancel('STAGE CANCELLED');
  // (a car picked in the garage with our drag lane kept for us, from the line or a race's start procedure: kept, and
  // DRIVE puts the new car on that line, Martin 4 Dec 2026 "allow me to change car until lights out"; cancel forgot it)
  if (drag?.phase !== 'off') drag?.cancel('DRAG RUN CANCELLED');
  layoutMenu();
}

// ---- garage menu: the picked car and every car's tile beside it (see garage.js)
let garage = null;
function layoutMenu() {
  garage?.sync(carId);
  gmap?.sync(carId);
  const d = $('#drivecar');
  // (the other city's track picked, ?tln=1: DRIVE says where it goes)
  const aw = board?.away;
  awayStill(aw?.city || null);
  if (d && !gmap) d.textContent = aw ? `${CARS[carId].short} · ${aw.name} · ${NAMES[aw.city]}` : stage ? `${CARS[carId].short} · ${board?.track === 'raadi' ? 'MAJORAADI' : board?.track === 'drag' ? 'ÜLENURME' : board?.track === 'rx' || (VANAMOISA && RX_PRACTICE && !trackPicked && rxBack()) ? 'VANAMÕISA RINGRADA' : 'TOOMEMÄGI'}` : TALLINN && board?.track === 'velo' ? `${CARS[carId].short} · VELODROME` : TAPA && (board?.track === 'rx' || (RX_PRACTICE && !trackPicked && rxBack())) ? `${CARS[carId].short} · TAPA AUTOCROSS` : (PARNU || RIGA) && board?.track === 'rx' ? `${CARS[carId].short} · RALLYCROSS` : RAPLA && board?.track === 'rx' ? `${CARS[carId].short} · SUPERMOTO` : VANTAA && (board?.track === 'rx' || (RX_PRACTICE && !trackPicked && rxBack())) ? `${CARS[carId].short} · VANTAA KART` : CARS[carId].short;
}

function buildMenu() {
  // (a car left out of every group still gets a place, at the end of the last one)
  const listed = new Set(CAR_GROUPS.flatMap((g) => g.ids));
  const defs = CAR_GROUPS.map((g, i) => ({ name: g.name, ids: [...g.ids, ...(i === CAR_GROUPS.length - 1 ? CAR_ORDER.filter((id) => !listed.has(id)) : [])] }));
  garage = createGarage({ root: $('#cards'), cars: CARS, groups: defs, picked: carId, onPick: (id) => setCar(id) });
  layoutMenu();
  // (gm from here on, not from when its file is in: with it the still picture behind the garage is never asked for, style.css)
  document.body.classList.toggle('gm', GARAGE_MAP);
  if (GARAGE_MAP) gmapSoon = import('./garagemap/index.js').then(mapGarage).catch((err) => { document.body.classList.remove('gm'); console.warn('the garage of before:', err); }).finally(() => { gmapSoon = null; });
  $('#drive').addEventListener('click', () => startDriving());
  // (a key typed into the name or the plate never gets here: those boxes keep their keys to themselves)
  addEventListener('keydown', (e) => {
    if (mode !== 'menu') return;
    // the garage's own letter keys (Martin 26 Nov): L opens and closes the lap times as on the road, and G goes
    // back to the car as Esc does, once there has been a drive to go back to (not the same G press that opened
    // the garage: the driving keys mark theirs as used)
    if (!e.repeat && !e.defaultPrevented && !e.ctrlKey && !e.metaKey && !e.altKey && !setup.isOpen) {
      if (e.code === 'KeyL') { e.preventDefault(); if (board?.open) board.hide(); else board?.show(); return; }
      if (e.code === 'KeyG' && drivenOnce && !board?.open) { e.preventDefault(); startDriving(true); return; }
    }
    if (board?.open) return;
    if (gmap && !e.ctrlKey && !e.metaKey && !e.altKey && gmap.key(e)) { e.preventDefault(); return; }
    if (e.code === 'ArrowRight' || e.code === 'ArrowLeft') garage.step(e.code === 'ArrowRight' ? 1 : -1);
    else if (e.code === 'ArrowDown') garage.slide(1);
    else if (e.code === 'ArrowUp') garage.slide(-1);
    else if (e.code === 'Enter' || e.code === 'Space') startDriving();
  });
}

// The garage of three countries over the one of before (GARAGE_MAP, src/garagemap/index.js): it is what is seen and pressed,
// the picks go to the track picker and setCar as ever. gmPick: what was picked there since the last drive, null when
// nothing was (DRIVE says CONTINUE then, and the car stays where it is).
// (is there an online race on a card's track: its own room's as the race list has it, another city's as askOnline brought it; src/race/racelive.js)
function raceOf({ city, gid }) {
  const own = city === CITY, away = own ? null : board.racing(city);
  if (gid === raceGid(city)) return own ? raceOn(raceMode?.view()) : !!away?.race;
  if (gid !== 'drag') return false;
  if (!own) return !!away?.drag;
  // (a pair stands on its run until the two leave the strip: one just judged is over)
  const over = dragLast && mp.serverNow() - Date.parse(dragLast.at) < 40000 ? dragLast.l.map((l) => l?.name).join() : null;
  return !!drag?.pairs?.some((p) => p[0]?.run && p[1]?.run && p.map((l) => l.name).join() !== over);
}
let gmap = null, gmapSoon = null, gmPick = null, gmTrack = null;     // (gmapSoon: its file still on the way)
// (a computer on the lowest graphics because it can do no more: not GRAPHICS LOW picked by hand, nor a browser that draws in software; ?lownote=1 shows it)
function lowNow() { return params.get('lownote') === '1' || (!isTouch && !chipGpu.software && gfx.mode === 'auto' && !navigator.webdriver && (!!xlow || gfx.level <= 1)); }
function mapGarage({ createGarageMap }) {
  const pick = (p) => { gmPick = p; };
  gmap = createGarageMap({ menu: $('#menu'), cars: CARS, groups: CAR_GROUPS, car: carId, city: board.away?.city || CITY, track: board.away?.track || board.track, small: isTouch, tight: smallPhone, calm: IOS || smallPhone,
    has: board.has, rec: (t) => board.rec(t.city, t.gid), mine: (t) => board.best(t.city, t.gid), on: board.online, race: raceOf, ask: () => { board.askOnline(); board.loadOthers(); },
    onCar: (id) => setCar(id),
    onTrack: (city, gid, drift) => { pick(gmTrack = drift ? { drift } : { gid }); board.pick(city, gid); layoutMenu(); },
    // (a place: the city's own track goes with it, for its counts and its still picture; none: back to the track picked before)
    onPlace: (p, gid) => { if (!p) { pick(gmTrack); return; } pick({ place: p }); board.pick(p.city, gid); layoutMenu(); },
    fresh: () => !!gmPick || !drivenOnce, low: lowNow });
  // (a page come from another city goes straight onto the road: its garage sleeps until it is opened)
  if (arrival || mode === 'drive') { gmap.sleep(); gmap.rest(); }
}
// the garage off the screen for a drive (its maps, and an older iPhone's pictures, out of the page meanwhile)
function menuGone() { $('#menu').classList.add('hidden'); gmap?.rest(); }
const wayAt = () => (gmPick?.drift ? 'drift' : gmPick?.place ? [gmPick.place.x, gmPick.place.z, gmPick.place.star || ''].join() : '');
// come from another city's garage with a place picked there (goCity's `at`)
let AT = params.has('go') ? params.get('at') || '' : '';
// what of the garage's pick the lines of startDriving do not know: true when it took the car along
function garageWay(forced) {
  const at = AT || (forced ? '' : wayAt()), p = gmPick;
  AT = ''; gmPick = gmTrack = null;
  if (raceMode?.holding || raceMode?.ghost) return false;
  if (at === 'drift') { setTimeout(goDrift, 0); return true; }
  if (at) {
    const [x, z, id] = at.split(',');
    if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
    setTimeout(() => dropAt(+x, +z, SPOTS.find((s) => s.id === id) || null), 0);
    return true;
  }
  // (the circuit picked where a drift run was asked for: the same start, a lap)
  if (p?.gid === 'toome' && driftRuns?.armed) driftRuns.off();
  // (the lap's start picked with the car somewhere in the town: there; beside it already, it stays)
  if (forced || p?.gid !== 'toome' || !drivenOnce || Math.hypot(car.x - startPose.x, car.z - startPose.z) < 60) return false;
  trackStart('toome');
  return true;
}

// The other city's tracks picked in the garage (?tln=1; Martin 28 Nov 2026: "have the background change to a fixed
// tallinn track drone shot. this way when i actual go drive in tallinn it does not seem to freeze the background"):
// a still picture of that city's drone shot behind the garage (public/menu-still.jpg, menu-still-tallinn.jpg; style.css
// body.away), and nothing drawn in 3D behind it. DRIVE carries the same picture over the reload (offTo), so nothing
// stops moving on the way. Back on this city's own tracks, the moving drone (or the car) again.
const STILL_PIC = { tartu: 'menu-still.jpg', tallinn: 'menu-still-tallinn.jpg', parnu: 'menu-still-parnu.jpg', rapla: 'menu-still-rapla.jpg', hameenlinna: 'menu-still-rapla.jpg', helsinki: 'menu-still-tallinn.jpg', riga: 'menu-still-riga.jpg' };      // (Hämeenlinna's own still when it has a face to show: Rapla's wood meanwhile, behind ?fin=1)
let awayPic = null;
// (a computer's far ground goes from its small photo to the packed one once the garage is up: src/world/terrain.js farPhoto)
setTimeout(function sharper() { if (!$('#loading').classList.contains('hidden')) setTimeout(sharper, 400); else terrain?.farPhoto(); }, 1000);
// (fetched quietly once the garage is up, so that the first tap on the other city shows it at once; until 22 Dec 2026 4 s
// after the page began, 0.7 MB in the middle of the loading bar beside this city's own map. The garage of three countries lies
// whole over these pictures, so its page asks for none of them: until 28 Dec 2026 every visit fetched a megabyte nobody saw)
if (TLN_FLAG && !GARAGE_MAP) setTimeout(function quietly() {
  if (!$('#loading').classList.contains('hidden')) { setTimeout(quietly, 1000); return; }
  for (const c of OTHERS) new Image().src = `${import.meta.env.BASE_URL}${STILL_PIC[c]}`;
}, 4000);
function awayStill(city) {
  if (city === awayPic) return;
  const b = document.body.classList;
  if (awayPic) b.remove('away', `away-${awayPic}`);
  awayPic = city;
  if (city) b.add('away', `away-${city}`);
}

let softwareTold = false;
// Off to the other city (?tln=1; Martin 28 Nov 2026: "clicking drive shows you a loading screen until everything is
// done in the background and you are put on the line"): the loading screen comes up saying where to, and the page
// loads again there, straight onto the road (src/city.js goCity; the new page shows the same screen from its first
// paint, index.html). The car picked goes along (it is kept in this browser).
// From the garage the loading screen is left out (Martin 28 Nov: "do not show the main linnaring loading screen in cases
// when im doing it from the garage. just let the drive button show loading progress"): the garage stays as it looks,
// DRIVE says LOADING, and the new page puts the same garage up from its first paint (index.html: a copy of the
// menu as it stood and a picture of what was behind it, kept for the one page load) with the load's progress on
// DRIVE, until the car is on the road. The city button while driving keeps the loading screen.
function offTo(city, track, name, garage = false, dch = '', at = '') {
  if (garage) {
    gmap?.freeze();
    // (DRIVE becomes the load's bar, a pulsing LOADING on it, the rest of the garage dimmed: style.css #drive.going.
    // The copy the next page puts up carries it, and index.html __bar fills it from there)
    const dv = $('#drive');
    dv.querySelector('b').textContent = 'LOADING';
    let fill = $('#drivefill');
    if (!fill) { fill = document.createElement('i'); fill.id = 'drivefill'; dv.prepend(fill); }
    dv.classList.add('going');
    document.body.classList.add('drivego');
    fill.style.transform = 'scaleX(0.04)';
    fill.animate?.([{ transform: 'scaleX(0)' }, { transform: 'scaleX(0.04)' }], { duration: 900, easing: 'ease-out' });
    $('#menu').style.pointerEvents = 'none';
    for (const i of document.querySelectorAll('#menu input')) i.setAttribute('value', i.value);     // (the name and plate typed: in the copy too)
    // (none behind the garage of three countries, which covers all of it)
    const bare = gmap ? 'none' : '';
    let shot = bare;
    // (the other city's still picture, as the garage showed it; the 3D view only where something else is behind it)
    if (gmap) { /* nothing of it would be seen */ } else if (STILL_PIC[city]) shot = new URL(`${import.meta.env.BASE_URL}${STILL_PIC[city]}`, location.href).href;
    else if (!still) try { drawScene(); shot = $('#view').toDataURL('image/jpeg', 0.72); } catch { /* the plain backdrop */ }
    // (its style sheets by address: the copy is a page of its own, in a frame, so that nothing of it is taken for the
    // real menu; a dev server has none to name and gets the loading screen)
    const css = [...document.querySelectorAll('link[rel="stylesheet"]')].map((l) => l.href);
    const R = document.documentElement;
    // The style sheets' own text goes along (Martin 28 Nov: "the very brief black screen during the refresh"): the
    // new page writes the copy in one go, styles and picture in it, so its very first paint is this garage and not
    // a dark page that the copy's sheets are still being fetched for. Addresses inside a sheet are made whole, as
    // its text no longer sits at the sheet's own address. Read from the browser's cache; 1.2 s at most.
    const keep = (pic, text) => sessionStorage.setItem('kvissuroam.ghost', JSON.stringify({ body: document.body.className, root: R.className, rootStyle: R.getAttribute('style') || '', css, cssText: text, html: $('#menu').innerHTML, shot: pic, at: Date.now() }));
    const whole = (text, base) => text.replace(/url\(\s*(['"]?)(?!data:|https?:|\/\/|#)([^'")]+)\1\s*\)/g, (m, q, u) => { try { return `url("${new URL(u, base).href}")`; } catch { return m; } });
    let left = false;
    const leave = (text) => {
      if (left) return;
      left = true;
      if (css.length) try { keep(shot, text); } catch { try { keep(bare, text); } catch { try { keep(bare, ''); } catch { /* no room: the loading screen shows */ } } }
      // (where the browser can, the old page stays in the picture until the new one has painted, and fades into it)
      const vt = document.createElement('style');
      vt.textContent = '@view-transition { navigation: auto; } ::view-transition-old(root), ::view-transition-new(root) { animation-duration: .12s; }';
      document.head.appendChild(vt);
      goCity(city, { drive: true, track: track === 'raadi' || track === 'velo' || track === 'rx' || track === 'speed' || track === 'drag' ? track : '', at });
    };
    audio.setBackground?.(true);
    Promise.all(css.map((h) => fetch(h, { cache: 'force-cache' }).then((r) => (r.ok ? r.text() : Promise.reject())).then((t) => whole(t, h)))).then((t) => leave(t.join('\n')), () => leave(''));
    setTimeout(() => leave(''), 1200);
    return;
  }
  // The city button while driving (Martin 29 Nov 2026: "lets not show the linnaring loadnin screen, but make a quick
  // transition to some degree of blus of the last stage of the game view ... and show some nice smooth loading bar an
  // then wake up in the new worl on the track chosen"): the last frame, drawn small and blurred (index.html
  // __cityFade), fades in over the road with a slim bar, and the new page puts the same up from its first paint, its
  // bar going on with the load, until the car is on that city's line and the blur fades away from it (cityWake).
  // (Tallinn's lap by its whole name, as its card in the garage has it: Martin 1 Dec, "add kloostrimetsa to")
  const label = `${city.toUpperCase()}${name ? ` · ${name === 'PIRITA-KOSE' ? 'PIRITA-KOSE-KLOOSTRIMETSA' : name}` : ''}`;
  if (window.__cityFade && !document.querySelector('#cityfade')) {
    let shot = '', tone = '';
    try {
      // (a small copy is all a blur needs: 256 pixels across, a few kB in the browser's session store)
      drawScene();
      const v = $('#view'), w = 256, h = Math.max(1, Math.round(w * v.height / Math.max(1, v.width)));
      const c = document.createElement('canvas');
      c.width = w; c.height = h;
      const x = c.getContext('2d');
      x.drawImage(v, 0, 0, w, h);
      shot = c.toDataURL('image/jpeg', 0.8);
      // (its mean colour under the picture, for the moment before the picture is decoded on the new page)
      x.drawImage(c, 0, 0, w, h, 0, 0, 1, 1);
      const [r, g, b] = x.getImageData(0, 0, 1, 1).data;
      tone = `#${((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1)}`;
    } catch { /* the plain dark ground */ }
    const fade = window.__cityFade({ shot, tone, label });
    fade.style.opacity = '0';
    fade.style.transition = 'opacity .45s ease-out';   // (the road blurs over in .45 s; Martin 1 Dec: slower, it came at once)
    fade.set(0.02);
    document.documentElement.appendChild(fade);
    input.enable(false);
    audio.setBackground?.(true);
    try { sessionStorage.setItem('kvissuroam.ghost', JSON.stringify({ kind: 'blur', shot, tone, label, p: 0.06, at: Date.now() })); } catch { /* no room: the new page shows the loading screen */ }
    requestAnimationFrame(() => { fade.style.opacity = '1'; fade.set(0.06); });
    setTimeout(() => {
      // (where the browser can, this page stays in the picture until the new one has painted, and fades into it)
      const vt = document.createElement('style');
      vt.textContent = '@view-transition { navigation: auto; } ::view-transition-old(root), ::view-transition-new(root) { animation-duration: .12s; }';
      document.head.appendChild(vt);
      goCity(city, { drive: true, track: track === 'raadi' || track === 'velo' || track === 'rx' || track === 'speed' || track === 'drag' ? track : '', dch, at });
    }, 480);                                         // (the blur fades in first: .45 s, above)
    return;
  }
  const L = $('#loading');
  document.documentElement.classList.add('go');
  L.querySelector('.tag').textContent = label;
  $('#loadmsg').textContent = `Off to ${TITLE[city]}…`;
  barTo(4, 40, 6);
  L.classList.remove('hidden');
  audio.setBackground?.(true);
  setTimeout(() => goCity(city, { drive: true, track: track === 'raadi' || track === 'velo' || track === 'rx' || track === 'speed' || track === 'drag' ? track : '', dch, at }), 60);     // (a frame for the screen to show)
}

let arrival = false;               // this page came from the other city straight onto the road (boot, ?go=1)
function startDriving(forced) {
  if (mode === 'drive' || tabAside) return;
  settling?.();                                     // (DRIVE's key under the loading bar: on at once, settleBehindBar)
  if (mode === 'menu' && board?.away && !forced && !raceMode?.holding && !raceMode?.ghost) { const a = board.away; offTo(a.city, a.track, a.name, true, '', wayAt()); return; }
  if (still && warmGate && !warmedUp() && !(readyWait && performance.now() - readyWait > 40000)) {
    if (!readyWait) { readyWait = performance.now(); showReady(); }
    return;
  }
  if (readyWait) { readyWait = 0; showReady(); }
  // (driving on here with the other city's tracks still up in the garage, by Esc, a replay or one's own race: the
  // garage is this city's again, so its next DRIVE does not load the other one)
  if (board?.away) board.home();
  $('#idlenote').classList.add('hidden');
  shadersReady();                                    // (where nothing waited for them: made ready from here on)
  if (car.spec.id !== carId) setCar(carId, true);   // a car picked during the drone flight
  mode = 'drive';
  stats.drive();
  if (HERE) setTimeout(hereDrop, 0);
  sayHighGave();
  driveT = performance.now();
  // the track picked on the start screen: DRIVE starts there. With Raadi picked always, unless the
  // car is at Raadi already (the line under DRIVE says RAADI; Martin 23 Nov: H, then the menu, then DRIVE stayed
  // at Toomemägi). With Toomemägi picked the car is only fetched from Raadi, and only after a pick.
  // (not in one's own race, from its count to its finish: with Raadi still picked a racer who had opened the garage
  // on the grid was sent to Raadi by DRIVE, fetched back by the grid and left on gravel tyres for the tarmac race)
  gmap?.sleep();
  const away = garageWay(forced);
  if (away) {
    // (a place, the drift course, or a start picked again from across the town: src/garagemap/)
    trackPicked = false;
    droveOnce = true;
  } else if (stage && !(raceMode?.holding || raceMode?.ghost)) {
    // (a circuit picked here is an explicit pick too: its tyres go on once the car is down, as with the
    // in-game buttons; Martin 23 Nov: a fresh game, RAADI picked, dropped there on road tyres)
    const toRaadi = board.track === 'raadi' && !atRaadi();
    if (toRaadi) stage.goStart();
    else if (board.track === 'drag') { if (trackPicked || !atDrag()) goDrag(); }
    else if (board.track === 'rx' && VANAMOISA) { if (trackPicked || !rxBack()) goRx(); }
    else if (board.track === 'toome' && trackPicked && (atRaadi() || atDrag() || (RX_FAR && rxBack()))) goHome();
    if (board.track === 'raadi' && (toRaadi || trackPicked)) tyrePending = { k: 'gravel', t: performance.now() };
    else if (board.track === 'toome' && (trackPicked || !droveOnce)) tyrePending = { k: 'road', t: performance.now() };
    trackPicked = false;
    droveOnce = true;
  } else if (!stage && drag && !(raceMode?.holding || raceMode?.ghost) && (dchKey || (board?.track === 'drag' && (trackPicked || !droveOnce)))) {
    // (Malmi's strip: come over for a challenge taken in another city, or its track picked)
    if (dchKey) drag.expectCall(20000);             // (nothing to choose on that line under GETTING READY either)
    goDrag();
    trackPicked = false;
    droveOnce = true;
  } else if (!stage && !(raceMode?.holding || raceMode?.ghost) && board?.track === 'velo' && (trackPicked || !droveOnce)) {
    // (Tallinn's VELODROME card picked: onto its back straight, Martin 1 Dec 2026; road tyres there in goVelo)
    goVelo();
    trackPicked = false;
    droveOnce = true;
  } else if (speedLap && !(raceMode?.holding || raceMode?.ghost) && board?.track === 'speed' && (trackPicked || !droveOnce)) {
    // (Riga's SPEEDWAY card picked: before its tapes)
    droveOnce = true;
    trackPicked = false;
    goSpeed();
  } else if (!stage && !(raceMode?.holding || raceMode?.ghost) && board?.track === 'rx' && (trackPicked || !droveOnce)) {
    // (Pärnu's RALLYCROSS card picked: onto its start corridor's line, Martin 8 Dec 2026)
    droveOnce = true;
    trackPicked = false;
    goRx();
  } else if (!stage && !droveOnce) {
    // (a city with no gravel stage, Tallinn: its lap's road tyres on a page's first DRIVE, as Toomemägi's above.
    // Gravel tyres put on at Majoraadi came along from Tartu and stayed on round Pirita-Kose, 29 Nov 2026)
    if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
    droveOnce = true;
  } else if (!stage && (PARNU || RAPLA || HML || RIGA) && board?.track === 'toome' && trackPicked && rxBack()) {
    // (AUDRU CIRCUIT picked again while on the rallycross: back to the start by the circuit)
    goHome();
    trackPicked = false;
  } else if (!stage && board?.track === 'toome' && trackPicked && (veloBack() || atDrag() || speedLap?.back || (RX_FAR && rxBack()))) {
    // (PIRITA-KOSE picked again while at the velodrome, or in Tapa, THUNDER on Malmi's runway: back to the lap's start)
    goHome();
    trackPicked = false;
  }
  // (a pick is used by this DRIVE or not at all: one left standing, the circuit's card picked while at the circuit,
  // kept the next garage from following the track the car was at)
  trackPicked = false;
  // (out of the garage with our drag lane kept for us: back onto that line, src/race/drag.js garage)
  if (drag?.held) goDrag();
  // (the car waits on the start's spot behind the menu: if somebody is standing there now, a free spot near it)
  if (!atRaadi() && Math.hypot(car.x - startPose.x, car.z - startPose.z) < 1) { const f = freeStart(); if (f !== startPose) place(f); lane?.begin(f.x, f.z); }
  parked.hold(smallPhone ? 20 : 8);                 // phones: no whole parked cars built while the drive starts (their plain forms stand there: parkedfar.js)
  // (work left for this DRIVE: the garage stays up with DRIVE as its loading bar until the road is ready, driveBar)
  const held = !(leftRoad && !away && sameRoad()) && driveBusy();
  if (!held) careful?.stop();
  if (held) {
    driveHold();
    still = false;                                  // (a phone's still picture stays on the garage meanwhile: its class goes at the end)
    intro = null; flyIn = null; camSwoop = 0;
    terrain.update(new THREE.Vector3(car.x, 0, car.z));
  } else if (still) {
    // phones: from the still picture straight to behind the car
    still = false;
    document.body.classList.remove('still');
  } else if (intro) {
    // from the drone to the chase position behind the car: a short fade, then a glide in from behind and over the car
    // (Martin, 16 Dec 2026, of the one second's flight from wherever the drone was, often a kilometre off: "a bit
    // hectic to be honest some times"; his pick of four, "fade, then a short push in"). `?flyin=old` the flight.
    flyIn = { t: 0, from: camera.position.clone(), q0: camera.quaternion.clone(), fov: camera.fov, dark: OLD_FLY ? 0 : FADE_OUT };
    intro = null;
    terrain.update(new THREE.Vector3(car.x, 0, car.z));   // start the sharp ground tiles around the car loading now
  } else camSwoop = 0.9;
  if (!held) { menuGone(); $('#hud').classList.remove('hidden'); }
  if (gpu.software && !softwareTold) { softwareTold = true; setTimeout(() => hud.toast(isTouch ? 'GRAPHICS CARD NOT IN USE · GAME WILL BE SLOW' : 'GRAPHICS CARD NOT IN USE · SEE OPTIONS (O)', 6000), 2500); }
  if (isTouch) {
    if (!held) $('#touch').classList.remove('hidden');
    wantFull = true;
    goFull();
  }
  if (held) audio.setBackground?.(true);
  audio.start();
  input.enable(!held);
  if (resume?.pose && !resume.told) { resume.told = true; setTimeout(() => hud.toast('BACK WHERE YOU WERE', 2500), 700); }
  camYaw = car.yaw; camSnap = true; droneYaw = car.yaw; droneDir.set(Math.sin(car.yaw), -Math.cos(car.yaw));
  // what DRIVE itself put in the scene (the race lights, markers, the car's own bits): its shaders built off the
  // page where the browser can (compileAsync), then first used a couple a frame by the work queue (see shadersReady).
  // Not all at once in the click: /stats of 25 Nov had 105 desktop freezes of 1-3 s inside the DRIVE button,
  // the menu's not yet finished shaders and DRIVE's own all waited for in one go.
  warmer.ready(scene).catch((err) => console.warn(err));
  if (gfx.switching) getReady();                     // (a shadow setting begun in the garage: its last shaders under GETTING READY)
  // Come from the other city (?go=1): this page's first drive starts on the line in the middle of the city, where the
  // places round it, their pictures and the ground's sharp squares are all still to be built. Under GETTING READY
  // (and the blur of the city left, see cityWake) that work is done in a hurry before anybody drives. It used to be
  // done in the first seconds of the drive: Martin's Xiaomi, 30 Nov 2026, Tallinn to Tartu, 5 hitches in 10 s, the
  // longest 250 ms, 4 of them building; in the container 13 jobs were queued as the blur lifted, 41 jobs and 170
  // things held back from the picture 4 s later. (The garage's own DRIVE has its drone's swing behind the car.)
  if (arrival) { arrival = false; getReady(true); }
  if (held) driveBar();
}

// DRIVE's own loading bar (Martin, 17 Dec 2026, his Xiaomi at Tallinn's velodrome with ?rich=1: 14 hitches in the
// first 23 s after DRIVE, the longest 558 ms, 5 drawing, 4 graphics card or browser, 4 building; then "when clicking
// drive, make sure to load as much as needed during drive loading bar (again better load here more than have hitches
// when starting actually driving)"). What DRIVE puts in motion (a track picked in the garage moves the car there, its
// map squares, the places round it and their pictures, the shaders DRIVE itself added) used to come under GETTING
// READY with the car already driving. Now the garage stays up and DRIVE itself is the bar, as for a garage DRIVE to
// another town (style.css #drive.going: the button fills from the left, LOADING pulses, the rest of the garage dims;
// Martin, that night: "clicking drive should not result in the main game loading screen", then "use that one still
// and once the road is ready open the game to the car"), until all of it is in: the map under the car, the queued
// building, the warmer's held things, the ground's sharp squares, a phone's pictures on their way back to the card,
// three frames drawn there and ten even frames after them; then the scene round the car drawn once each way
// (drawRound, phones too here), and the garage opens onto the car. 15 s at most. Behind the garage the frames are drawn
// as when driving, the camera already behind the car: a computer's garage keeps a copy of its last frame over them
// (#garageshot), a phone its still picture. Where nothing is left to do at DRIVE no bar is shown: the drone's glide
// as before. `?drivebar=0` the old way.
const DRIVE_BAR = params.get('drivebar') !== '0';
// What the start of a drive still has to bring in, whichever cover lies over the road: the queue, the warmer, the ground, the card.
const startBusy = () => jobs.pending > 0 || warmer.waiting > 0 || warmer.unbuilt > 0 || shadersLeft() || terrain?.pending() > 0 || (shrinker?.pending || 0) > 0
  || cardQueue.length > 0 || firstDraws.waiting > 0 || warmer.soonLeft > 0 || !carWhole();
// And half a second of it with nothing more to bring before the road is shown (he, 29 Dec 2026): what asks for a file as the car comes near queues its
// building only once that is here, a moment after everything else looked done. `calm(clear, now)`: true once `clear` has held so long.
const CALM_OPEN = 500;
function calmFor(ms = CALM_OPEN) { let from = 0; return (clear, now) => { if (!clear) { from = 0; return false; } from ||= now; return now - from >= ms; }; }
// A cover's time is up (`over(now - t0)`) at its cap, but not while what it waits for is still coming in, `CAP_MOST` at most (Martin, 30 Dec 2026, his
// Xiaomi in Helsinki: the road was shown at the cap with the car's body and the walls still held back; "load a bit more before"). Coming in: some
// count of what is left has changed within the last 5 s, so a file that never comes holds nobody.
const ghosted = () => document.documentElement.classList.contains('ghosted');     // (the blur or the garage of the city come from still lies over the road)
// Whether DRIVE's bar or such a copy lies over the road: nobody drives yet. Whatever counts or judges frames (hitches, the steady rate, the level, the
// first half minute) asks this, and counts from `openT` (Martin, 31 Dec 2026, his Xiaomi come over to Biķernieki's rallycross: the shaders made one a frame
// behind the copy stood in the account as hitches of the drive's first 30 s, and the rate went to 30 a second for them)
const barOrGhost = () => driveBarUp || ghosted();
const CAP_MOST = 45000;
const leftNow = () => [jobs.pending, warmer.waiting, warmer.unbuilt, shadersLeft() ? 1 : 0, terrain?.pending() || 0, shrinker?.pending || 0, cardQueue.length, firstDraws.waiting, carWhole() ? 0 : 1];
function capFor(cap) {
  let was = '', at = performance.now();
  return (ms) => {
    const left = leftNow(), sig = left.join(), t = performance.now();
    if (sig !== was) { was = sig; at = t; }
    return ms > CAP_MOST || (ms > cap && (t - at > 5000 || !left.some((n) => n > 0)));
  };
}
// (our own car with its scanned body on, or as whole as it gets)
let wholeOf = null, wholeIs = false;
function carWhole() {
  if (wholeOf !== model) {
    const m = wholeOf = model; wholeIs = false;
    const yes = () => { if (wholeOf === m) wholeIs = true; };
    Promise.resolve(m?.ready).then(yes, yes);
  }
  return wholeIs;
}
let driveBarOn = false, driveBarUp = false, driveT0 = 0;
// Back to the road the car was left on (Martin, 28 Dec 2026, Hämeenlinna: "clicked Garage. then clicked continue and it started loading
// again. just for a quick trip to the garage"): the same car on the same spot was driving there a moment ago, so whatever is left in the queue
// goes on a little a frame as it did then, and the garage opens at once. The bar only for what stops the road itself.
let leftRoad = null;                 // where the garage was opened, with which car (openGarage); null: that road was not ready either
const sameRoad = () => leftRoad.car === car && Math.hypot(car.x - leftRoad.x, car.z - leftRoad.z) < 3 && world.ready(car.x, car.z)
  && !readyOn && !dropping && !respawning && !gfx.switching && !((shrinker?.pending || 0) > 0);
// (the parked cars' models: a phone built none before DRIVE and held them 8 s past it, then built them one by one
// while somebody drove, a scanned body 100 to 250 MB churned each; under the bar now, a short pause between them.
// An iPhone keeps its hold: its reloads at DRIVE came from that churn, bar or not. Waited for 6 s at most: a spot with
// eleven kinds round it, Tallinn's start, is ten seconds of them on a phone; the rest go on after, as before)
const PARK_NOW = isTouch && !tightPhone && params.get('parkbar') !== '0', PARK_WAIT = 6000;
const driveBusy = () => DRIVE_BAR && !driveBarOn && !document.documentElement.classList.contains('ghosted') && (readyOn > 0 || jobs.pending > 0
  || warmer.waiting > 0 || warmer.unbuilt > 0 || shadersLeft() || terrain?.pending() > 0 || !world.ready(car.x, car.z) || (shrinker?.pending || 0) > 0 || drawnSincePlaced < 3
  || gfx.switching || dropping || respawning || cardQueue.length > 0 || warmer.soonLeft > 0 || (PARK_NOW && !!parked?.busy));
const busyWhat = () => [readyOn > 0 && 'getting ready', jobs.pending > 0 && `queue ${jobs.pending} (${jobs.first})`, warmer.waiting > 0 && `warmer ${warmer.waiting}`,
  (warmer.unbuilt > 0 || shadersLeft()) && `shaders ${warmer.unbuilt}`, terrain?.pending() > 0 && 'ground', !world.ready(car.x, car.z) && 'map square', (shrinker?.pending || 0) > 0 && 'pictures',
  gfx.switching && 'graphics level', cardQueue.length > 0 && `to the card ${cardQueue.length}`, firstDraws.waiting > 0 && `first drawings ${firstDraws.waiting}`, parked?.busy && 'parked cars'].filter(Boolean);
let driveLabel = '';
// (the garage held: DRIVE as the bar, a computer's last garage frame kept over the road being readied)
function driveHold() {
  driveBarUp = true; driveT0 = performance.now(); window.__driveWhy = busyWhat();
  if (PARK_NOW) parked?.release?.(true);
  const dv = $('#drive'), b = dv.querySelector('b');
  driveLabel = b.textContent; b.textContent = 'LOADING';
  let fill = $('#drivefill');
  if (!fill) { fill = document.createElement('i'); fill.id = 'drivefill'; dv.prepend(fill); }
  dv.classList.add('going');
  document.body.classList.add('drivego');
  fill.getAnimations?.().forEach((a) => a.cancel());
  fill.style.transform = 'scaleX(0.92)';
  fill.animate?.([{ transform: 'scaleX(0.04)' }, { transform: 'scaleX(0.6)', offset: 0.3 }, { transform: 'scaleX(0.92)' }], { duration: 7000, easing: 'cubic-bezier(.2,.7,.3,1)' });
  $('#menu').style.pointerEvents = 'none';
  if (!document.body.classList.contains('still')) {
    // (the frame as the garage showed it: drawn once more and copied, before the camera goes behind the car)
    try {
      const v = $('#view');
      drawScene();
      let c = $('#garageshot');
      if (!c) { c = document.createElement('canvas'); c.id = 'garageshot'; document.body.appendChild(c); }
      c.width = v.width; c.height = v.height;
      c.getContext('2d').drawImage(v, 0, 0);
      c.classList.remove('gone');
    } catch { /* the road being readied shows instead */ }
  }
}
function driveOpen() {
  driveBarUp = false; openT = performance.now();
  careful?.stop();                                  // (what comes from here on is the warmer's, a little a frame)
  if (warmer.unbuilt > 0 || shadersLeft()) warmer.asideUnbuilt();     // (at the bar's cap: what is still being built comes in when it is done)
  if (PARK_NOW) parked?.release?.(false);
  if (smallPhone) parked?.hold(20);                 // (from the open road on, not from the press)
  const dv = $('#drive'), fill = $('#drivefill');
  fill?.getAnimations?.().forEach((a) => a.cancel());
  if (fill) fill.style.transform = 'scaleX(1)';
  const done = () => {
    dv.classList.remove('going');
    if (driveLabel) dv.querySelector('b').textContent = driveLabel;
    document.body.classList.remove('drivego');
    $('#menu').style.pointerEvents = '';
    const c = $('#garageshot');
    if (mode !== 'drive') { c?.classList.add('gone'); document.body.classList.toggle('still', still); return; }
    menuGone();
    $('#hud').classList.remove('hidden');
    if (isTouch) $('#touch').classList.remove('hidden');
    document.body.classList.remove('still');
    c?.classList.add('gone');                       // (fades off the road: style.css)
    input.enable(true);
    audio.setBackground?.(document.hidden || tabAside);
  };
  setTimeout(done, 200);                            // (the bar seen whole a moment)
}
function driveBar() {
  driveBarOn = true;
  const t0 = driveT0 || performance.now(), CAP = 15000, gaps = [];
  let last = t0, round = false;
  const calm = calmFor(), over = capFor(CAP);
  const busyNow = () => readyOn > 0 || startBusy() || !world.ready(car.x, car.z)
    || drawnSincePlaced < 3 || gfx.switching || dropping || respawning || (!!parked?.busy && performance.now() - t0 < PARK_WAIT);
  const end = () => { driveBarOn = false; driveOpen(); };
  const look = () => {
    try {
      if (mode !== 'drive') { end(); return; }
      const now = performance.now();
      gaps.push(now - last); last = now;
      if (gaps.length > 10) gaps.shift();
      const busy = busyNow(), still = calm(!busy, now);
      if (busy) gaps.length = 0;
      const mid = gaps.length ? [...gaps].sort((a, b) => a - b)[gaps.length >> 1] : 0;
      const even = gaps.length >= 10 && still && Math.max(...gaps) < Math.max(80, 2 * mid);
      if (even && !round && now - t0 < CAP) { round = true; rounded = false; drawRound(true); gaps.length = 0; requestAnimationFrame(look); return; }
      if (even || over(now - t0) || tabAside) { if (!even) console.info('drive bar gone at the cap', busyWhat().join(', ') || 'frames uneven'); window.__driveBar = Math.round(now - t0); end(); return; }
      requestAnimationFrame(look);
    } catch (err) { console.error(err); end(); }
  };
  requestAnimationFrame(look);
}

// Full screen on phones. The browser drops it when you switch to another app and only lets a page ask
// again from a tap, so any tap while not in full screen asks for it again. That starts with the first
// tap in the opening menu, where the browser's own bars leave the garage little room.
// The FULL button in the top bar turns that off and on (and full screen on a computer). An iPhone has no
// full screen for pages: there FULL, and a pill in the garage, tell how to get rid of the browser's bars while they
// are up (src/iphonefull.js, 26 Dec 2026; no button there before). None in the game started from a Home Screen.
let wantFull = isTouch && !TURNED, fullAsked = false;
const fullOn = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
function goFull() {
  const el = document.documentElement;
  const ask = el.requestFullscreen ? () => el.requestFullscreen({ navigationUI: 'hide' }) : el.webkitRequestFullscreen && (() => el.webkitRequestFullscreen());
  if (fullOn() || fullAsked || !ask) return;
  fullAsked = true;
  Promise.resolve().then(ask).then(() => screen.orientation?.lock?.('landscape')).catch(() => {})
    .finally(() => { fullAsked = false; });
}
for (const ev of ['pointerup', 'touchend']) addEventListener(ev, () => { if (wantFull && !document.hidden) goFull(); }, { passive: true, capture: true });
const canFull = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
const installed = matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches || navigator.standalone === true;
const fullBtn = $('#fullbtn');
if (!installed && canFull) {
  fullBtn.classList.remove('hidden');
  document.body.classList.add('fullbtn');
  const mark = () => fullBtn.classList.toggle('on', fullOn());
  document.addEventListener('fullscreenchange', mark);
  document.addEventListener('webkitfullscreenchange', mark);
}
let phoneFull = null;
if (!installed && !canFull && IPHONE && !TURNED) {
  import('./iphonefull.js').then((m) => { phoneFull = m.createIphoneFull({ btn: fullBtn, menu: $('#menu'), toast: (t, ms) => hud?.toast(t, ms), count: (k) => stats.trouble(k) }); }).catch(() => {});
}
function toggleFull() {
  if (phoneFull) { phoneFull.show(); return; }
  if (fullOn()) {
    wantFull = false;                       // a phone stops asking again on every tap until FULL is pressed again
    (document.exitFullscreen || document.webkitExitFullscreen)?.call(document)?.catch?.(() => {});
  } else {
    wantFull = isTouch;
    goFull();
  }
}

let drivenOnce = false;
// (in the garage Esc goes back to the car, once there is a drive to go back to; the lap times board
// catches its own Esc first)
// (with the other city's tracks up in the garage too, ?tln=1: back to the car is back to this city's road, where
// it stands. Esc and G loaded the other city, as DRIVE does there, 29 Nov 2026)
addEventListener('keydown', (e) => { if (e.code === 'Escape' && mode === 'menu' && (drivenOnce || gmap) && !board?.open) { e.preventDefault(); e.stopImmediatePropagation(); if (!gmap?.back() && drivenOnce) startDriving(true); } }, true);
function openGarage() {
  if (mode !== 'drive') return;
  // (come from another city and G pressed at once: the garage of three countries is a moment away, the one of before is not shown for it)
  if (gmapSoon) { gmapSoon.then(openGarage); return; }
  // the track picker on the track the car is at, the one H would take it back to (asked before the garage ends a lap:
  // a timed lap's own track), so that DRIVE leaves it there; a pick in the garage still moves it. Pärnu and Tallinn too
  // (Martin 10 Dec 2026: the Audru circuit driven, the garage still showed the rallycross and DRIVE said RALLYCROSS)
  const here = trackPicked ? null : speedLap?.back ? 'speed' : stage ? (atRaadi() ? 'raadi' : atDrag() ? 'drag' : RX_FAR && rxBack() ? (RX_PRACTICE ? '' : 'rx') : 'toome')
    : (PARNU || RAPLA || HML || RIGA) && rx ? (audruBack() === 'rx' ? 'rx' : 'toome') : atDrag() ? 'drag' : RX_FAR ? (rxBack() ? (RX_PRACTICE ? '' : 'rx') : velo && veloBack() ? 'velo' : 'toome') : velo ? (veloBack() ? 'velo' : 'toome') : null;
  drivenOnce = true;
  stats.count('garage');
  stats.phase('menu');
  board?.hide(); optEl.classList.add('hidden');
  closeMap();
  watch?.stop();
  drone?.land(true);
  mode = 'menu';
  input.enable(false);
  $('#menu').classList.remove('hidden');
  $('#hud').classList.add('hidden');
  $('#touch').classList.add('hidden');
  $('#sunk').classList.add('hidden');
  if (car.inWater) { if (stage && atRaadi()) stage.goStart(); else goHome(); }    // (a Raadi pond: its stage start)
  else if (car.crash) standUp(car);             // (left in the middle of a crash: on its wheels where it is)
  // The garage ends a timed lap and a stage run (Martin 26 Nov: it was a free brake, G and G again stopped a
  // car from 80 km/h in 1.2 m with the clock still running, and no car check can see one instant stop). The
  // stage's count is left as it is: it starts again after the garage. In one's own online race, after the
  // lights, the car keeps its speed instead: the race's clock is the server's, and a stop is no gain then.
  lapMove = 'garage';
  race?.cancel('LAP CANCELLED · GARAGE', false, 'jump');
  if (rx?.counting) rx.cancel('LAP CANCELLED · GARAGE');     // (the second track's lap the same: the rallycross, SUPERMOTO, Tapa, Vantaa)
  if (stage?.phase === 'run') stage.cancel('STAGE CANCELLED · GARAGE');
  if (!drag?.garage()) drag?.cancel('DRAG RUN CANCELLED');   // (waiting on the drag line: the lane is kept, src/race/drag.js garage)
  fixBonnet(car);                               // (the garage puts a fresh bonnet on: Martin 27 Nov)
  pirita?.mend();
  rplKart?.mend();                                    // (and Rapla's wrapped bundles)
  vantaa?.mend();                                     // (and Vantaa's stacks)
  thunder?.mend();                                    // (and Helsinki Thunder's rows of tyres and its cones)
  bikernieki?.mend();                                 // (and Biķernieki's stacks of tyres)
  speedway?.mend();                                   // (the speedway's cones)
  hmlTrack?.mend();                                   // (and Ahvenisto's rallycross's)
  rxPlace?.mend();                                    // (and the Audru rallycross's tyre walls)
  rplSm?.resetRidges();                               // (and the supermoto loop's ski pyramids)
  carWet?.reset();                                    // (and washes the car: src/cars/carwet.js)
  tartuPronksi?.mend();                               // (and stands the Pirita lap's tyre walls and bridge bollards up again: Martin 1 Dec)
  if (!(raceMode?.ghost && !raceMode?.holding)) car.vx = car.vy = car.yawRate = 0;
  leftRoad = readyOn || dropping || respawning || drawnSincePlaced < 3 ? null : { car, x: car.x, z: car.z };
  gmPick = null;
  gmap?.open(CITY, here === null ? board?.track : here);
  if (here !== null) { board?.follow(here); layoutMenu(); }      // ('': at a track with no card, none lit)
}

// A car left standing on the map with nobody at the controls goes to the garage, off the map for everyone
// (src/idlepark.js; ?idle=<seconds> for trying it out, ?idle=0 never). The garage says why until the next DRIVE.
// Only while the server is over 90 % full, and a bus always (Martin 26 Nov); with room after 20 minutes (LOOSE_S).
// ?idle=<seconds> is judged whatever the server says, unless &room=1 asks for the server's word to count
// (&loose=<seconds>: the wait with room). With nobody there for 20 minutes anywhere (an hour while watching
// someone) the page goes offline until somebody is back (&rest=<seconds> to try it).
// (an automated test run is never judged unless it asks: many of them leave a car standing for minutes)
const idleS = params.has('idle') ? +params.get('idle') || Infinity : navigator.webdriver ? Infinity : undefined;
const idleAlways = params.has('idle') && !params.has('room');
const restS = params.has('rest') ? +params.get('rest') || Infinity : navigator.webdriver ? Infinity : REST_S;
const idlePark = createIdlePark({
  idle: idleS, loose: params.has('loose') ? +params.get('loose') || Infinity : undefined, warn: idleS < 30 ? 5 : undefined, spread: idleS < 30 ? 3 : undefined,
  show: (n) => hud.toast(`IDLE · BACK TO GARAGE IN ${n}`, 1600),
  hide: () => hud.untoast('IDLE · '),
  park() {
    stats.count('idle');
    closeOverlays();
    openGarage();
    $('#idlenote').classList.remove('hidden');
  },
});

// nobody at this page for restS (an hour while watching someone): offline until somebody is back. Each frame, and
// every 30 s for a hidden tab, which draws none. Not on the map in view: there the idle rule sends the car to the
// garage first, and the garage starts this clock afresh (Martin 26 Nov: 20 minutes standing, then 20 in the garage)
function restCheck() {
  if (!mp) return;
  if (tabAside) { mp.rest(); return; }          // (another tab plays: offline until CONTINUE HERE)
  const map = mode === 'drive' && !document.hidden && !watch?.active;
  if (!map && Date.now() - idlePark.here > restS * 1000 * (watch?.active ? 3 : 1)) mp.rest(); else mp.wake();
}
setInterval(restCheck, 30000);

// Another tab took the game up (CONTINUE HERE there, src/onetab.js): this one stands aside as an idle car does, to
// the garage (a timed lap or a stage run ends there, a spectator stops watching), and goes offline. A racer leaves
// the race first, as with the race button: off the grid before the lights, QUIT after them (gone with the connection
// alone, the server would hold the race open 45 s for the page to come back). It draws nothing and makes no sound
// meanwhile, and shows the same question as a tab opened while another plays.
function standAside() {
  if (tabAside) return;
  tabAside = true;
  $('#othertab').classList.remove('hidden');
  // (arrived by the city button, a copy of the page left still up: CONTINUE HERE is under it)
  if (document.querySelector('#cityfade, #ghost')) { window.__cityFadeDone = window.__ghostDone = true; document.querySelector('#cityfade')?.remove(); $('#ghost')?.remove(); document.documentElement.classList.remove('ghosted'); }
  if (readyWait) { readyWait = 0; showReady(); }
  if (mode === 'drive') { closeOverlays(); openGarage(); }
  const rv = mp?.online ? raceMode?.view() : null;
  if (rv?.on && rv.racers?.some((x) => x.id === mp.id && !x.out && x.ms == null)) mp.raceSend({ t: 'rj', on: 0 });
  mp?.rest();
  audio.setBackground?.(true);
  gfx.setAside(true);
}
// CONTINUE HERE (steal: from the tab that plays), or by itself when this tab is in front and no tab plays any more
// (free). Back online in the garage; a tab that waited at its start loads now.
let taking = false, bootWait = null;
async function continueHere(steal) {
  if (!tabAside || taking) return;
  taking = true;
  let ok = false;
  try { ok = await (steal ? oneTab.take() : oneTab.free()); } finally { taking = false; }
  if (!ok || !tabAside) return;
  tabAside = false;
  $('#othertab').classList.add('hidden');
  if (steal) stats.count('tabs');
  audio.setBackground?.(document.hidden);
  gfx.setAside(false); gfx.hold(3);
  quietAt = performance.now(); clock.reset?.(); settle = 1.5;      // (the first frames after the pause are no hitch)
  mp?.wake();
  if (bootWait) { const go = bootWait; bootWait = null; go(); }
}
$('#tabhere').addEventListener('click', () => continueHere(true));
setInterval(() => { if (tabAside && !document.hidden && document.hasFocus()) continueHere(false); }, 1500);

// A lap record's replay (src/race/replay.js), from a time on the LAP TIMES board (desktop): fetched, then watched
// like another player's car once we are on the map (from the garage: DRIVE first). A Raadi stage replay takes our
// car to the stage's start first, so the stage's bales and tape are there around it.
let replayAsk = 0;
// (lap, place: another of the car's three best drivers' than the record, by its lap's id: src/race/board.js replayOf)
// (city: another city's, from its times on LAP TIMES: watched there, watchAway)
async function watchReplay(track, carOf, lap = 0, place = 0, city = CITY) {
  if (city !== CITY) { watchAway(city, [track, carOf, lap, place]); return; }
  if (track === 'drag') { watchDragHist(null, carOf, lap); return; }
  if (raceMode?.holding || raceMode?.ghost) { hud.toast('NOT DURING YOUR RACE', 1800); return; }
  const fromBoard = !!board?.open;               // (opened from LAP TIMES: BACK TO LAP TIMES beside BACK TO MY CAR, and Esc)
  const ask = ++replayAsk;
  let rp = null;
  // (an ERM jump's: carOf is its id on the jump board, src/world/ermboard.js)
  // (a terrace lap's: carOf is its id on the TV tower's board, src/world/tln/towerboard.js)
  // (a drift lap's: carOf is its id on Rapla's drift board, src/race/board.js)
  try { rp = track === 'ermjump' ? await mp.loadJumpReplay(carOf) : track === 'towerlap' ? await mp.loadTowerReplay(carOf) : track === 'drift' ? await mp.loadDriftReplay(carOf) : await mp.loadReplay(track, carOf, lap, place); } catch { /* none */ }
  if (ask !== replayAsk) return;
  if (!rp) { hud.toast('REPLAY NOT AVAILABLE', 2200); return; }
  board.hide();
  closeOverlays();
  if (mode !== 'drive') startDriving(true);
  let moved = false;
  const t0 = performance.now();
  const go = () => {
    if (ask !== replayAsk) return;
    if (mode !== 'drive' || dropping || respawning || bigmap.isOpen) { if (performance.now() - t0 < 60000) requestAnimationFrame(go); return; }
    if (track === 'raadi' && stage && !atRaadi() && !moved) { moved = true; stage.goStart(); requestAnimationFrame(go); return; }
    watch.start(mp.playReplay(track === 'velo' ? { ...rp, tag: rp.tag || `REPLAY · ${fmtTime((rp.lapMs || rp.ms) / 1000, 3)}` } : rp));
    if (!watch.active) { mp.stopReplay(); return; }
    if (fromBoard) watch.backTo(lapsBack);
  };
  go();
}
// Another city's replay (Martin 27 Dec 2026, "cant check replay for 530d", Tallinn's times open on another city's page): a
// lap is watched on its own map, so the page goes to that city as its button does, and the replay asked for waits in the
// browser's session for the page that opens there (awayReplay, at its start)
const AWAY_RP = 'kvissuroam.awayReplay';
function watchAway(city, ask) {
  if (raceMode?.holding || raceMode?.ghost) { hud.toast('NOT DURING YOUR RACE', 1800); return; }
  try { sessionStorage.setItem(AWAY_RP, JSON.stringify({ city, ask, at: Date.now() })); } catch { hud.toast('REPLAY NOT AVAILABLE', 2200); return; }
  board.hide();
  offTo(city, '', CITY_LAP[city], mode === 'menu');
}
function awayReplay() {
  let v = null;
  try { v = JSON.parse(sessionStorage.getItem(AWAY_RP)); sessionStorage.removeItem(AWAY_RP); } catch { /* none */ }
  if (!v || v.city !== CITY || !Array.isArray(v.ask) || !(Date.now() - v.at < 180000) || !watch) return;
  const t0 = performance.now();
  // (once the car is on the road here and what covered the way is gone)
  const wait = setInterval(() => {
    if (performance.now() - t0 > 120000) { clearInterval(wait); return; }
    if (mode !== 'drive' || dropping || respawning || flyIn || $('#cityfade') || $('#ghost') || !$('#loading').classList.contains('hidden')) return;
    clearInterval(wait);
    watchReplay(...v.ask);
  }, 250);
}
// BACK TO LAP TIMES (Martin 20 Dec 2026): the board again on the tab, city and scroll it was left at (board.js reopen)
function lapsBack() {
  if (mode !== 'drive' || overlayOpen()) return;
  board?.reopen();
}

// The drag race's action replay (src/race/dragreplay.js): both cars from 2 s before green to past the line, on this
// page's copy of the race fitted to the timeslip's figures, watched as a lap record's replay is, with its own cameras
// (dragView). Nothing loaded before REPLAY is pressed; the other driver's car is already this page's, ours is made
// ready as another player's would be.
let dragRp = null;
function watchDragReplay() {
  if (!watch || !drag || mode !== 'drive' || dropping || respawning) return;
  const r = drag.replayData();
  if (!r?.a) { hud.toast('NO REPLAY OF THIS RUN', 1800); return; }
  const tag = (x) => (x?.res && !x.res.dnf && Number.isFinite(x.res.et) ? `R/T ${x.res.rt < 0 ? '−' : ''}${Math.abs(x.res.rt).toFixed(3)} · ET ${x.res.et.toFixed(3)}` : x?.res?.red ? 'RED LIGHT' : 'NO TIME');
  const label = r.b ? 'DRAG RACE REPLAY' : 'DRAG RUN REPLAY';
  const a = { ...r.a, track: 'drag', car: r.me.car, name: r.me.name, tag: tag(r.me), drag: true, label, endS: 1.2, inp: null };
  const b = r.b && r.them?.car ? { ...r.b, track: 'drag', car: r.them.car, name: r.them.name, tag: tag(r.them), drag: true } : null;
  closeOverlays();
  const specA = CARS[r.me.car], specB = b ? CARS[r.them.car] : null;
  dragRp = { t0: r.t0, specA, specB, view: {}, cuts: dragPlan(r.a, b ? r.b : null, r.t0, specA, specB), r: { a: r.a, b: b ? r.b : null } };
  watch.start(mp.playPair(a, b));
  if (!watch.active) { mp.stopReplay(); dragRp = null; return; }
  document.body.classList.add('dragrp');
}
// A race's replay for the strip's history (Martin 3 Dec 2026: "replay button to last drag races"): once the server has
// judged the race it gives this page a key (worker/drag.js close, 'rpk'); when the run's tape is written down (a few
// seconds past the line) its two cars go to the server packed (dragreplay.js packPair, a few KB), in the work queue.
// The other driver's page sends it too, and the first one is kept. Given up after 90 s or another run.
let dragRpKey = null;
function dragReplaySend() {
  const k = dragRpKey;
  if (!drag || performance.now() - k.at > 90000) { dragRpKey = null; return; }
  const ok = drag.replayFor(k.run);
  if (ok === 'wait') return;
  dragRpKey = null;
  if (ok !== 'yes') return;
  const r = drag.replayData();
  if (!r?.a) return;
  dragPack(r, jobs).then((p) => fetch(api('/api/dragreplay'), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ id: k.id, k: k.k, ...p }) }))
    .catch(() => { /* offline: no replay of it on the list */ });
}
// REPLAY on a race of LAST DRAG RACES (draghist.js): its two cars from the server, played as the race's own replay is,
// with the names, cars and what drove them as the list has them
let dragHistAsk = 0;
// (best: a car's best quarter mile on LAP TIMES, Martin 4 Dec 2026 "add replays to best drag times": the replay of the
// race it was driven in, kept with the board's replays (worker/index.js dragBestKeep) with that race's entry for e; lap:
// the second or third best driver's, by its id)
async function watchDragHist(e, best = null, lap = 0) {
  if (!watch || !(e?.rp || best)) return;
  const fromBoard = !!board?.open;
  if (raceMode?.holding || raceMode?.ghost) { hud.toast('NOT DURING YOUR RACE', 1800); return; }
  if (drag && (drag.phase === 'tree' || drag.phase === 'run')) { hud.toast('NOT ON A RUN', 1800); return; }
  const ask = ++dragHistAsk;
  let r = null;
  try {
    const res = await fetch(api(lap ? `/api/replay?lap=${lap}` : best ? `/api/replay?track=drag&car=${encodeURIComponent(best)}` : `/api/dragreplay?id=${encodeURIComponent(e.id)}`), { cache: 'no-store' });
    if (res.ok) { const j = await res.json(); if (best) e = j.e; r = await dragUnpack(j); }
  } catch { /* none */ }
  if (ask !== dragHistAsk) return;
  if (!Array.isArray(e?.l)) r = null;
  if (!r?.a) { hud.toast('REPLAY NOT AVAILABLE', 2200); return; }
  const sa = e.l[r.la], sb = e.l[1 - r.la];
  if (!sa || !CARS[sa.car]) { hud.toast('REPLAY NOT AVAILABLE', 2200); return; }
  const tag = (s) => (s.red ? 'RED LIGHT' : s.foul ? 'OUT OF LANE' : s.nc ? 'NOT COUNTED' : Number.isFinite(s.et) ? `R/T ${s.rt < 0 ? '−' : ''}${Math.abs(s.rt).toFixed(3)} · ET ${s.et.toFixed(3)}` : 'NO TIME');
  const two = !!(r.b && sb && CARS[sb.car]);
  const a = { ...r.a, track: 'drag', car: sa.car, name: sa.name, tag: tag(sa), drag: true, label: two ? 'DRAG RACE REPLAY' : 'DRAG RUN REPLAY', endS: 1.2, inp: sa.inp || 'kb' };
  const b = two ? { ...r.b, track: 'drag', car: sb.car, name: sb.name, tag: tag(sb), drag: true, inp: sb.inp || 'kb' } : null;
  board?.hide();
  closeOverlays();
  if (mode !== 'drive') startDriving(true);
  const t0 = performance.now();
  const go = () => {
    if (ask !== dragHistAsk) return;
    if (mode !== 'drive' || dropping || respawning || bigmap.isOpen) { if (performance.now() - t0 < 60000) requestAnimationFrame(go); return; }
    if (watch.active) watch.stop();
    const specA = CARS[a.car], specB = b ? CARS[b.car] : null;
    dragRp = { t0: r.t0, specA, specB, view: {}, cuts: dragPlan(r.a, b ? r.b : null, r.t0, specA, specB), r: { a: r.a, b: b ? r.b : null }, hist: e.id ?? null };
    watch.start(mp.playPair(a, b));
    if (!watch.active) { mp.stopReplay(); dragRp = null; return; }
    document.body.classList.add('dragrp');
    if (fromBoard) watch.backTo(lapsBack);
  };
  go();
}
// the replay's camera this frame (null: not playing one)
function dragView() {
  if (!dragRp) return null;
  const A = mp.remote('~replay');
  if (!watch?.active || watch.id !== '~replay' || !A?.rp?.drag) { dragRp = null; document.body.classList.remove('dragrp'); return null; }
  const B = mp.remote('~replay2');
  return dragCam(dragRp.cuts, A.pose, B?.pose || null, dragRp.specA, dragRp.specB, dragRp.t0 + A.rp.t, (x, z) => world.heightAt(x, z), camera.aspect, dragRp.view);
}

// JUMP TO PLAYER while watching someone (Martin 29 Nov 2026: "jump to the player which will take you then in a standstill
// behind where the player just was"): your car, stopped, a car's length and a gap behind the watched car, facing their
// way, on the same level as them (a bridge's deck, a roof); else the nearest dry street round them. No way into a race:
// watching is refused in your own race, your lap or stage run ended when the watching began, and the jump is a
// teleport to the stage as any other (stage.teleported). Those on a timed lap or in a race pass through other cars, so
// a car dropped behind them cannot spoil their run (hotlap ghosting).
let watchJump = false;
function jumpBehind(p, o) {
  if (mode !== 'drive' || dropping || respawning) return;
  if (raceMode?.holding || raceMode?.ghost) { hud.toast('NOT DURING YOUR RACE', 1800); return; }
  const fx = Math.sin(p.yaw), fz = -Math.cos(p.yaw);
  const gap = (p.halfLen || 2.2) + (car.halfLen || 2.2) + 3.5;
  let pose = null;
  for (const d of [gap, gap + 4, gap + 9, gap + 16]) {
    const q = { x: p.x - fx * d, z: p.z - fz * d, yaw: p.yaw, y: p.y };
    if (!insideBoundary(q.x, q.z)) continue;
    const y = roofLevel(world, q) ?? dryLevel(around(q), q);
    // (the level they drive on, not the ground under a bridge they are on; a slope rises or falls that far)
    if (y === null || Math.abs(y - p.y) > 1.5 + d * 0.15) continue;
    pose = { ...q, y };
    break;
  }
  if (!pose) {
    pose = searchDry(world, p.x, p.z, bigmap.nearestRoad, { from: 0, to: 150 });
    if (pose && Math.cos(pose.yaw - p.yaw) < 0) pose.yaw += Math.PI;     // (along their way, not against it)
  }
  if (!pose) { hud.toast('NO ROOM FOR THE CAR THERE', 1800); return; }
  stage?.teleported();
  stats.count('watchjump');
  history.length = 0;
  watchJump = true;
  try { place(pose); } finally { watchJump = false; }
  hud.toast(`BEHIND ${o.name.toUpperCase()}`, 2000);
}

let placedAt = -1e9;               // when the car was last put somewhere (ms)
// frames drawn since then: GETTING READY stays over the first few (see getReadyStep)
let drawnSincePlaced = 0;
// why the car is being put somewhere else in one go, for the game stats when that ends a timed lap (src/stats.js lap):
// home (START, H, the TOOMEMÄGI button), map, garage; anything else is 'other'. Forgotten as a lap starts.
let lapMove = '';
// keep: R (back to a spot of the same drive) and the picture coming back after lost graphics keep the bonnet
// as it was; every other move (H, a track button, the map, a race's grid, the stage's or the drag line's start)
// puts a fresh one on (Martin 27 Nov: "make the bonnet come back after garage or movement to other world")
function place(pose, keep = false) {
  hop = null;
  bikGate?.placed();
  driftSteer?.placed();
  drag?.placed();                                  // (put anywhere but onto the drag strip's line: a drag run is off)
  velo?.teleported();                              // (and a velodrome lap: R too, its laps are short)
  driftRuns?.off();                                // (and a drift run)
  if (!keep) { driftT = -1e9; driftLast = false; }
  if (!(RIGA && keep && raceMode?.ghost)) rx?.teleported();      // (and a rallycross lap; not for R in a race that is driven on it: hopBack)
  speedLap?.teleported(keep);                         // (and a speedway lap)
  if (!keep) rxAt = circAt = -1e9;
  ways?.put(keep ? 'same' : '');
  if (!keep) { veloAt = -1e9; veloRedo = false; }  // (H goes back to the velodrome only from a drive that was on it; R keeps it)
  watch?.stop();                                   // (put somewhere: back in your own car)
  if (!(keep && drone?.stays)) drone?.land(true);  // (R with the camera left standing: it goes on standing)
  recNote.hide();                                  // (and the other city's record pill goes)
  const moved = Math.hypot(car.x - pose.x, car.z - pose.z);
  placedAt = performance.now();
  drawnSincePlaced = 0;
  // (while the squares under them are still there; let into the picture by the warmer, or a new shader of theirs is made in the drawing that first
  // shows it, out on the road: Hanasaari's fence after a jump, 25 Dec 2026)
  if (moved > 400) warmer.scope(() => jobs.finishPlaces());
  audruFar?.at(pose);                               // (put back at Audru: the circuit is on its way at once, under GETTING READY)
  if (moved > 30) stats.mark(moved > 400 ? 'put across the map' : 'put somewhere near');       // (for a freeze that comes right after: src/stats.js)
  if (!keep) fixBonnet(car);
  resetCar(car, { ...pose, y: pose.y ?? world.heightAt(pose.x, pose.z) });
  lane?.placed(pose.x, pose.z);                     // (onto the start lane's road, by R or the map: it passes through the others to the line)
  shrinker?.jump(scene, pose.x, pose.z);          // pictures of this spot that were resting come back now (phonetex.js)
  // (or a phone's rung with shadows has been waiting for such a moment: `gate` in src/quality.js)
  if (mode === 'drive' && ((shrinker?.pending || 0) > 0 || !world.ready(pose.x, pose.z) || (!keep && gfx.eager))) getReady();
  // (and a move of over 400 m: START, H or a track's button from across the town. GETTING READY stays over the building
  // work the new spot queued, done in a hurry meanwhile, 6 s at most, and the scene is drawn round the car at its end.
  // Martin, 18 Dec 2026, his Xiaomi on HIGH at Toomemägi's start: "29 hitches in the last 57 s ... 12 building ... 19 of
  // them in the first 30 s after a start"; the map squares and ground of the new spot were built for 3 s after GETTING
  // READY had gone, 0.7 s after START. "to load before the car spawns is always ok behind the loading screen")
  if (mode === 'drive' && !keep && moved > 400 && !hopping) { getReady(true, 6000); readyRound = true; }
  wetAt = null; wreckAt = null; roofPut = null;
  ermJump?.reset();
  towerLap?.reset();
  if (!keep) { audruPlace?.resetCones(); hmlTrack?.resetCones(); }            // (the Audru circuit's knocked cones stand again; R leaves them lying)
  if (!keep) { rxPlace?.resetRidges(); rplSm?.resetRidges(); }             // (and the Audru rallycross's cut markers)
  camYaw = car.yaw; camSnap = true; droneYaw = car.yaw; droneDir.set(Math.sin(car.yaw), -Math.cos(car.yaw));
  launch = null;
  $('#sunk').classList.add('hidden');
}

// H and the home button: back to the start of the circuit the car is at (Raadi's stage start when out at
// Raadi, Martin 23 Nov; the TOOMEMÄGI button still goes to Küüni from there)
function homeHere() {
  if (stage && mode === 'drive' && atRaadi()) { raceMode?.out('map'); stage.goStart(); }
  else if (RIGA && mode === 'drive' && ((driftRuns?.armed && performance.now() - driftT < 20000) || (driftRuns?.drifting && !race?.running))) goDrift();      // (its loop is the rallycross's road too)
  // (a drift that is over, however long ago and whichever way the car stands now, in the loop or on the road before it: that ground is the rallycross's
  // too, and H went to its spawn. Martin, 2 Jan 2027: "if i finish a drift and click H then it puts me on rallycross")
  else if (driftLast && mode === 'drive' && rxBack()) goDrift();
  else if (mode === 'drive' && (RX_FAR || HML || RIGA) && rxBack()) goRx();        // (on Tapa's autocross, Vantaa's kart track, Ahvenisto's or Biķernieki's rallycross: back before its line)
  else if (mode === 'drive' && veloBack()) goVelo();
  else if (mode === 'drive' && speedLap?.back) goSpeed();                     // (on Biķernieki's speedway: before its tapes)
  // (Ahvenisto's drift layout: back in its start box while the car is on it, or was some seconds ago; from a timed lap, the lap's start)
  else if (mode === 'drive' && driftRuns && (driftRuns.armed || !race?.running) && performance.now() - driftT < 20000) goDrift();
  // (Pärnu: back to the start of the Audru track the car is on or just came off, the rallycross's or the circuit's, as H
  // on Tartu's and Tallinn's laps; anywhere else, the junction by both)
  else if (mode === 'drive' && PARNU) { const b = audruBack(); if (b === 'rx') goRx(); else if (b === 'circuit') goCircuit(); else goHome(); }
  // (Rapla: one spot for H and START from both laps, KART's and SUPERMOTO's: the general spawn, src/world/rpl/home.js)
  else if (mode === 'drive' && RAPLA) goRaplaReset();
  // (at the drag strip: back on its line, Martin 27 Nov: "i wonder if H should put you back on start of drag?")
  else if (mode === 'drive' && atDrag()) goDrag();
  else goHome();
}
// the drag strip (?drag=1, desktops): at it, and onto its line from anywhere (the DRAG STRIP button, H there, DRIVE
// with ÜLENURME picked), on road tyres
function atDrag() { return !!drag && drag.here; }
// The track LAP TIMES opens on (Martin 27 Nov: "default open the track that is closest to you ... makes the lap times
// when finished in raadi for instance more relevant"; 29 Nov: opened beside a driver on the Majoraadi stage, it showed
// Toomemägi). A card just picked in the garage: that one (null, the board takes the pick). One's own stage run, drag
// run, lap or race: its track. Else the car looked at, the watched one while spectating: the track it is at, in the
// garage the garage's card, while driving the track timed on last (within 10 minutes) and else the nearest one.
let lastTimed = null;                  // { id, t }: the track of the last lap or stage run started or ended
const timedOn = (id) => { lastTimed = { id, t: performance.now() }; };
function boardTrack() {
  if (mode === 'menu' && trackPicked) return null;
  if (driftRuns && (driftRuns.armed || !race?.running) && !ways?.on && performance.now() - driftT < 60000) return 'drift';       // (Ahvenisto: off a drift run)
  const watching = !!watch?.active;
  if (!watching) {
    if (stageBusy()) return 'raadi';
    if (speedLap?.running || speedLap?.on) return 'speed';
    if (velo?.running || velo?.on) return 'velo';          // (on the Pirita velodrome: its own tab)
    if (!RX_PRACTICE && (rx?.running || rx?.on)) return 'rx';                // (on the Audru rallycross: its own tab)
    if (ermJump && ermJump.ago < JUMP_SHOW_S && mode === 'drive') return 'ermjump';     // (on the ERM's roof, or just off it)
    if (drag?.busy) return 'drag';
    if (race.running || raceMode?.holding || raceMode?.ghost) return RIGA && !race.running ? 'rx' : 'toome';
  }
  const at = (watching && watch.focus) || car;
  // (metres to each: the stage's points are within 280 m of its park's middle, the strip 200 m each way of its own)
  // (race.js `nearest` looks only a few hundred metres round: further off, the lap's points one by one)
  let dl = race.track.nearest(at.x, at.z).d;
  if (!Number.isFinite(dl)) for (const [x, z] of race.track.P) dl = Math.min(dl, Math.hypot(at.x - x, at.z - z));
  const d = { toome: dl };
  if (RAADI) d.raadi = Math.max(0, Math.hypot(at.x - 2660, at.z - 470) - 280);
  if (RX_FAR && !RX_PRACTICE) d.rx = rxBox(at.x, at.z) ? 0 : Math.hypot(at.x - RX_P[0][0], at.z - RX_P[0][1]);
  if (speedLap) d.speed = speedLap.away(at.x, at.z);
  if (velo) d.velo = Math.max(0, Math.hypot(at.x + 849.67, at.z + 9.96) - 80);
  if (drag) d.drag = Math.max(0, Math.hypot(at.x - DRAG_MID[0], at.z - DRAG_MID[1]) - 200);
  // at one: within the reach that puts the car on it (the stage's 600 m circle, the strip's 2 km one, Malmi's 900 m, 300 m of the lap)
  if (d.raadi !== undefined && d.raadi < 320) return 'raadi';
  if (d.drag !== undefined && d.drag < DRAG_COURSE.near - 200) return 'drag';
  if (d.velo !== undefined && d.velo < 40) return 'velo';
  if (d.rx === 0) return 'rx';
  if (d.speed === 0) return 'speed';
  if (d.toome < 300) return 'toome';
  if (mode === 'menu') return null;
  if (!watching && lastTimed && performance.now() - lastTimed.t < 600000 && d[lastTimed.id] !== undefined) return lastTimed.id;
  return Object.keys(d).reduce((a, b) => (d[b] < d[a] ? b : a));
}
function goDrag(lane = -1) {
  if (!drag || mode !== 'drive') return false;
  // (out of a race, off a stage run and back in one's own car first, and then onto the line whatever the strip's own
  // rule for driving into a lane says: a racer was put out of the race by this button and left standing where they
  // were, as the page still has them racing until the server answers, and a spectator's button did nothing, 29 Nov 2026)
  watch?.stop();
  raceMode?.out('map'); stage?.teleported();
  const ok = drag.goLine(car, true, false, lane);
  if (ok && tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
  return ok;
}
// (after the name, in brackets, how many are on a timed stage run now, on the line or past green, ourselves too
// (Martin 26 Nov: "After majoraadi text, show in brackets how many are on an active timed stage"); nothing when
// nobody is. The others by what their cars send, as `staged` for the race vote)
let pillAt = null, pillN = -1;
const stageIds = new Set();            // (who of the others is on a run there, for the online list: src/net/people.js)
function trackPills() {
  const at = atRaadi(), n = (mp?.hotNear(2660, 470, 600) || 0) + (stageBusy() ? 1 : 0);
  if (at === pillAt && n === pillN) return;
  pillAt = at; pillN = n;
  const b = document.querySelector('#trackpills [data-act="track-raadi"]');
  if (!b) return;
  b.lastChild.textContent = (at ? '↺ MAJORAADI' : 'MAJORAADI') + (n ? ` (${n})` : '');
  b.classList.toggle('here', at);
  b.title = (at ? 'Back to the stage start (H)' : 'Majoraadi rally stage start') + (n ? ` · ${n} on a timed run now` : '');
}

// the ÜLENURME pill: how many hold a lane on the drag strip now, in brackets, as MAJORAADI's (Martin 3 Dec 2026); a dot
// on it while somebody waits for an opponent; the phone's line over the online list (src/race/draglive.js)
let dragPillV = -1;
function dragPill() {
  if (dragLive.ver === dragPillV) return;
  dragPillV = dragLive.ver;
  const n = dragLive.count, wt = dragLive.rows.wait.some((w) => !w.me);
  const b = document.querySelector('#trackpills [data-act="track-drag"]');
  if (b) {
    const many = n ? ` (${n})` : '', sm = b.querySelector('.sm');
    if (sm) { b.querySelector('.lg').textContent = `${DRAG_COURSE.name} DRAG${many}`; sm.textContent = `DRAG${many}`; } else b.lastChild.textContent = `${DRAG_COURSE.name}${many}`;
    b.classList.toggle('dlw', wt);
    b.title = `Drag strip at ${DRAG_COURSE.at} (H there: back on the line)${n ? ` · ${n} on the strip now` : ''}${wt ? ' · somebody waiting for an opponent' : ''}`;
  }
  if (bigmap?.isOpen) people.showRoster();
}

// How many are online in each city, in brackets on the city button (Martin 28 Nov 2026: "would be cool to see how many
// people are online (in brackets for both perhaps)", then: "just show the button to be tallinn and only the other
// cities online players in brackets as you see your own online players in the usual place"): the other city's name
// and count, asked of its room every half minute while the button shows.
let cityCountAt = 0;
function cityCounts() {
  const now = performance.now();
  if (!TLN_FLAG || mode !== 'drive' || document.hidden || now - cityCountAt < 2000) return;
  cityCountAt = now;
  board?.askOnline();
  recNote.tick();
  for (const el of document.querySelectorAll('#trackpills [data-n]')) {
    const c = el.dataset.n === 'here' ? CITY : el.dataset.n === 'there' ? OTHERS[0] : el.dataset.n;
    const n = board?.online(c);
    // (a full room: FULL in place of its count, Martin 2 Dec 2026)
    const t = board?.full(c) ? ' (FULL)' : n == null ? '' : ` (${n})`;
    if (el.textContent !== t) el.textContent = t;
  }
  // (a phone's flags, src/citybar.js: how many in all of that country's cities, yours with them)
  for (const el of document.querySelectorAll('#trackpills [data-ln]')) {
    let n = 0;
    for (const c of CITIES) if (countryOf(c) === el.dataset.ln) n += c === CITY ? (mp.shown ? mp.present().length + 1 : 0) : board?.online(c) || 0;
    if (el.textContent !== `${n}`) el.textContent = n;
  }
}

// the other city (?tln=1): the page loads again there. In a race, a second tap within 3 s, as leaving drops the race
let cityTap = 0;
// the driving screen's city row shown for another country (a flag pill in it, ?fin=1): that country's cities and the
// flags of the others, the online counts asked again for the buttons now there
function landRow(btn) {
  btn?.blur?.();
  const row = document.querySelector('#trackpills .crow');
  if (!row || !cityRow) return;
  row.innerHTML = cityRow(btn.dataset.land);
  cityCountAt = 0; cityCounts();
}

function switchCity(btn, city) {
  btn?.blur?.();
  const to = city || btn?.dataset?.city || OTHERS[0];
  if (raceMode?.ghost && performance.now() - cityTap > 3000) {
    cityTap = performance.now();
    hud.toast(`TAP AGAIN TO LEAVE THE RACE FOR ${NAMES[to]}`, 3000);
    return;
  }
  offTo(to, '', CITY_LAP[to]);
}

// the TOOMEMÄGI (PIRITA-KOSE) and MAJORAADI buttons, and Tartu's map spots of the same names and Ülenurme's (src/world/spots.js)
function trackStart(which) {
  if (which === 'toome') { if (PARNU) goCircuit(); else if (RAPLA) goRaplaReset(); else goHome(); if (mode === 'drive') tyrePending = { k: 'road', t: performance.now() }; }
  else if (which === 'raadi' && mode === 'drive' && stage) { raceMode?.out('map'); stage.goStart(); tyrePending = { k: 'gravel', t: performance.now() }; }
  else if (which === 'drag') goDrag();             // (Tartu's Ülenurme spot: onto a free lane's line, as the ÜLENURME button)
  else if (which === 'speed') goSpeed();
  else if (which === 'rx') goRx();                 // (Vantaa's kart track: before its line, as H there)
}

// The Pirita velodrome's own spot (Martin 1 Dec 2026: "Create a spawn place to the opposite striaght of the
// start/finish line. If the playr has been inside the velodrome or driving it and falls over the edge, then clicking H
// will put back to this spawn place"): on the back straight across from the line, a little in from the middle of the
// track, facing the way the laps go (-u there). The VELODROME button goes there too.
function veloSpawn() {
  const t = -Math.PI / 2, r = veloSe(t, VELO_IN) + (veloSe(t, VELO_OUT) - veloSe(t, VELO_IN)) * 0.4;
  const [x, z] = veloXZ(0, -r), [x1, z1] = veloXZ(-1, -r);
  return { x, z, yaw: Math.atan2(x1 - x, -(z1 - z)) };
}
// H puts the car back there when it left the velodrome under 10 s ago (over the edge it can fly a fair way), or later
// while it is within 30 m of the outer edge
function veloBack() {
  if (!velo || veloAt < 0) return false;
  return performance.now() - veloAt < 10000 || veloWhere(car.x, car.z).dout < 30;
}
function goVelo() {
  if (!velo || mode !== 'drive') return;
  lapMove = 'home';
  watch?.stop();
  raceMode?.out('start');
  stage?.teleported();
  history.length = 0;
  wetAt = null;
  place(veloSpawn());
  veloAt = performance.now();
  veloRedo = !velodroom?.info().built;
  if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
}

// Which of Pärnu's two Audru tracks H goes back to (Martin 9 Dec 2026: a lap of the circuit, a car change, H, "it took me
// to cross track"; 10 Dec: the rallycross, the garage, H, "it puts me to the circuit spawn ... gravel tires also on").
// A timed lap's own track. Else by where the car is (audruPart): on a track's own part, that track; by either (the
// stretch they share, the rallycross's gravel where the circuit runs near, the circuit's road beside the rallycross),
// the track whose own part the car was on last (rxAt, circAt), or the nearer if none since it was put there; off both,
// the one it left under 10 s of driving ago. At the spawn, or away from both: '' (the spawn).
// (until 10 Dec the circuit counted up to 32 m from its middle and the rallycross only 6 m past its border, so a car
// stopped beside the gravel where the circuit runs near read as on the circuit; and on an rallycross lap the car often
// touched the circuit's road where the two meet, which counted as the circuit's own: H on the shared stretch went there
// too. The garage's minutes ran out the 10 s besides.)
const CIRC_ON = 9, CIRC_BY = 32;                  // m from the circuit's middle line: on its road; by it (run-offs, kerbs)
const RX_ON = 6, RX_BY = CIRC_BY - CIRC_ON;       // m past the rallycross's border: on it (as rxrules.js onCourse); by it
const circD = (x, z) => race.track.nearest(x, z, -1, 40).d;
// 'apron' (the spawn's), 'rx' / 'circuit' (on that track and well away from the other), 'by' (by either and not on one
// alone), or '' (away from both)
function audruPart(x, z) {
  // (Rapla: on the SUPERMOTO lap's own ground, its gravel or its bridge; on the kart track; neither)
  if (RX_FAR) return rxBox(x, z) ? 'rx' : '';
  if (HML) return ways?.on ? 'rx' : '';            // (by the turn it took: src/race/ahvtracks.js)
  if (RAPLA) return rx?.on ? 'rx' : circD(x, z) < 6 ? 'circuit' : '';
  if (RIGA) {                                      // (Biķernieki: two hundred metres of one road, driven the opposite ways)
    const onRx = rxBox(x, z) && rxWhere(x, z).out < RX_ON, onCirc = circD(x, z) < CIRC_ON;
    return onRx && onCirc ? (bikRxWay(x, z, car.yaw) ? 'rx' : 'circuit') : onRx ? 'rx' : onCirc ? 'circuit' : '';
  }
  if (audruApron(x, z)) return 'apron';
  const rOut = rxBox(x, z) ? rxWhere(x, z).out : Infinity, dc = circD(x, z);
  if (rOut < RX_ON && dc >= CIRC_BY) return 'rx';
  if (dc < CIRC_ON && rOut >= RX_BY) return 'circuit';
  if (rOut < RX_BY || dc < CIRC_BY) return 'by';
  return '';
}
// the nearer of the two by their borders, for a car put by both
function audruNearer(x, z) {
  const rOut = rxBox(x, z) ? rxWhere(x, z).out : Infinity;
  return rOut <= circD(x, z) - CIRC_ON ? 'rx' : 'circuit';
}
function audruBack() {
  if (!(PARNU || RAPLA || HML || RIGA || RX_FAR) || !rx) return '';
  if (HML) return ways.on ? 'rx' : '';
  if (rx.running) return 'rx';
  if (RX_FAR) return rxBox(car.x, car.z) ? 'rx' : '';           // (nothing else is near it)
  if (race?.running) return 'circuit';
  const at = audruPart(car.x, car.z), last = Math.max(rxAt, circAt);
  if (at === 'apron') return '';
  if (at === 'rx' || at === 'circuit') return at;
  if (at === 'by') return last > -1e9 ? (rxAt > circAt ? 'rx' : 'circuit') : audruNearer(car.x, car.z);
  if (audruT - last > 10000) return '';
  return rxAt > circAt ? 'rx' : 'circuit';
}
// Biķernieki: a drift is what the car was last on, until it is away from that course, on a lap of the rallycross, in an online race or put somewhere (place)
function lastDrift() {
  if (raceMode?.ghost || raceMode?.holding || rx?.running) return false;
  return driftRuns.drifting || driftRuns.armed || (driftLast && driftRuns.beside(car.x, car.z));
}
function rxBack() { return audruBack() === 'rx'; }
// Ahvenisto's DRIFT button: the grid before the line and its gantry, the run's box on the screen at once. The tyres stay as they are:
// gravel ones slide the easier, road ones the quicker
function goDrift() {
  if (!driftRuns || mode !== 'drive') return;
  lapMove = 'home';
  watch?.stop();
  raceMode?.out('start');
  history.length = 0;
  wetAt = null;
  race?.cancel('', false, 'jump', true);             // (a lap begun at the line 20 m ahead ran on, its clock with it, for a car put back within 40 m)
  place(parts[CITY].DRIFT_SPAWN);
  driftSteer?.begin(car.x, car.z);
  driftRuns.begin();
  driftT = performance.now();
}
// onto the course where the gravel begins after the hook's hairpin, facing down it to the finish line (Martin 8 Dec 2026;
// the start corridor's painted line until then: rxrules.js spawnPose)
function goRx(out = null) {
  if (!rx || mode !== 'drive') return;
  // (out of a race first, as every track's button: it said NOT DURING YOUR RACE and stayed, the one way out of a
  // race that refused, until 8 Dec 2026)
  lapMove = 'home';
  watch?.stop();
  raceMode?.out('start');
  stage?.teleported();
  history.length = 0;
  wetAt = null;
  // (Rapla: SUPERMOTO starts at the town's one spot for H and START too, Martin 17 Dec 2026: "rapla supermoto spawn to
  // the general spawn location"; on its bridge until then)
  place(RAPLA ? freeStart() : out || rxSpawn());
  ways?.put('rx');
  rxAt = audruT;
  // (on the gravel: its tyres on, Martin 8 Dec 2026; Vantaa's kart track is tarmac, and Biķernieki's pale half is hard)
  if (!VANTAA && !RIGA && !VANAMOISA) tyrePending = { k: 'gravel', t: performance.now() };
  else if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
}

// Biķernieki's speedway: before its tapes, on gravel tyres (its button, card, star and H there)
function goSpeed(out = null) {
  if (!speedLap || mode !== 'drive') return;
  lapMove = 'home';
  watch?.stop();
  raceMode?.out('start');
  history.length = 0;
  wetAt = null;
  place(out || speedLap.spawnPose());
  speedLap.put();
  speedway?.mend();
  tyrePending = { k: 'gravel', t: performance.now() };
}

// The gate at Biķernieki's start (src/world/riga/bikgate.js; Martin, 1 Jan 2027: "is it possible to keep the speed you are driving through the portal in the next spawn? Old town van start from
// standstill"): through its left side onto the speedway, its right the rallycross, each on the straight before its last bends with the speed, gear and revs the car had. It drives on there from its first
// frame (2 Jan: "the game puts you to the track with the car standing still during loading for ahalf a sec and then only starting to move. perhaps let the movement happen still"): the cover of a far move
// is left out (`hopping` in place). Only where that map square is not in yet does it wait, its own step left out meanwhile (hopHolds).
let hopping = false;
function hopHolds() {
  if (!hop) return false;
  const h = hop;
  if (!world.ready(car.x, car.z) && performance.now() - h.at < 9000) { car.vx = 0; return true; }
  hop = null;
  car.vx = h.v; car.gear = h.gear; car.rpm = h.rpm;
  return false;
}
const gateOff = () => !!(race?.running || rx?.running || speedLap?.running || raceMode?.holding || raceMode?.ghost || watch?.active);
function gateGo(to, v) {
  if (mode !== 'drive' || dropping || respawning) return;
  if (to === 'city') { const s = SPOTS.find((q) => q.id === 'melngalvji'); if (s) { audio.portal?.(8); dropAt(s.x, s.z, s); } return; }
  const { gear, rpm } = car, pose = parts.riga.GATE_OUT[to]();
  hopping = true;
  try { if (to === 'rx') goRx(pose); else goSpeed(pose); } finally { hopping = false; }
  hop = { v, gear, rpm, at: performance.now() };
  hopHolds();
  audio.portal?.(v);
}

// Pärnu's AUDRU CIRCUIT button: the circuit's own spot before its last corner (the start is the junction by the rallycross)
function goCircuit() {
  if (!circuitPose) return goHome();
  lapMove = 'home';
  raceMode?.out('start');
  stage?.teleported();
  history.length = 0;
  wetAt = null;
  place(circuitPose);
  circAt = audruT;
  lane?.begin(circuitPose.x, circuitPose.z);
  // (its road tyres, as the AUDRU CIRCUIT button: H that took the car here from the rallycross left its gravel ones on)
  if (mode === 'drive' && tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
}

// Rapla's H and START (Martin 17 Dec 2026, a screenshot: "let the rapla reset / H for both tracks be here"): on KART's
// tarmac after its lap point 438, before the left hander under the SUPERMOTO bridge's far foot, facing along the lap
// (north), the bridge coming down on the left. The KART button too since 19 Dec; SUPERMOTO
// starts here too since that afternoon (goRx).
// (since 19 Dec every way into Rapla: RAPLA_HOME in src/world/rpl/home.js, the page's startPose; a free spot near it when
// somebody stands there, freeStart)
function goRaplaReset() {
  lapMove = 'home';
  watch?.stop();
  raceMode?.out('start');
  stage?.teleported();
  history.length = 0;
  wetAt = null;
  place(freeStart());
  // (on the tarmac: road tyres, as the KART button)
  if (tyres === 'gravel') tyrePending = { k: 'road', t: performance.now() };
}

function goHome() {
  lapMove = 'home';
  raceMode?.out('start');
  stage?.teleported();
  history.length = 0;
  wetAt = null;
  const f = freeStart();
  place(f);
  lane?.begin(f.x, f.z);
}

// R: back to the newest remembered spot that is dry. After a plunge into the water that is a spot at
// least three seconds before the car went in and 15 m from where it did, with no water round it (on a
// bridge: the whole car on the deck); if no such spot is remembered, the nearest dry street.
// Up on a house's roof (Martin, 26 Nov 2026: "if there is a house you cannot get down from, like some sharp edges
// round the roof edge, then the first R puts you back on the roof and the next R puts you somewhere near it"): the
// spots remembered on the roof are tried first, as any are; R again from where that put the car, before it has
// driven ROOF_R_FAR from there, is the street next to the house.
const ROOF_R_FAR = 6;
let roofPut = null;                // where R last put the car back on a roof
let respawning = false;
function hopBack({ x, z }) { race?.hopped(x, z); if (RIGA && raceMode?.ghost) rx?.hopped(x, z); }      // (the lap goes on from there)
async function goLastSpot() {
  if (respawning) return;
  // (R while watching our drag race's replay, 3 Dec 2026 test flow F56: the replay ends and the car goes back onto the
  // line; it went to the last spot on the road with the race's banner gone)
  if (dragRp && watch?.active) watch.stop();
  if (drag?.again()) return;                     // (after a drag run: straight back onto the line)
  if (drag?.lineAgain()) return;                   // (where the line is, off it after the garage or another car: onto it)
  if (drag?.pin) return;                           // (held on its line: nowhere to go back to; Backspace leaves the lane)
  respawning = true;
  try {
    const sx = wetAt ? wetAt.x : car.x, sz = wetAt ? wetAt.z : car.z;
    if (roofPut && !wetAt && Math.hypot(car.x - roofPut.x, car.z - roofPut.z) < ROOF_R_FAR && Math.abs(car.y - roofPut.y) < 3) {
      for (let i = history.length - 1; i >= 0; i--) if (history[i].roof) history.splice(i, 1);
      const down = searchDry(world, sx, sz, bigmap.nearestRoad, { from: 0, to: 250 });
      if (down) {
        place(down, true);
        hopBack(down);
        if (race?.running) stats.lap('r');
        if (stage?.reset(car.time)) stats.stage('reset');
        return;
      }
    }
    // (off its roof after a crash: a spot at least three seconds before the wall, so lying there a while buys nothing)
    const opts = wetAt ? { ref: wetAt.t, sx, sz, minAge: 3, minDist: 15 } : { ref: wreckAt ? wreckAt.t : car.time, sx, sz, minAge: 3, minDist: 0 };
    let pick = pickFromHistory(world, history, opts);
    for (let k = 0; pick?.wait && k < 20; k++) {
      // (a spot far back along the route may be in a part of the map that is not loaded any more)
      getReady();
      await world.loadAround(pick.wait.x, pick.wait.z, 80);
      if (!world.ready(pick.wait.x, pick.wait.z)) history.pop();
      pick = pickFromHistory(world, history, opts);
    }
    if (pick?.wait) pick = null;
    // (a Raadi run with no spot of its own left to go back to: the stage's start, not the nearest dry street,
    // which may be further along the stage)
    if (!pick && stage?.running) return stage.goStart();
    if (!pick) pick = searchDry(world, sx, sz, bigmap.nearestRoad);
    if (!pick) return stage && atRaadi() ? stage.goStart() : goHome();
    place(pick, true);
    if (pick.roof) roofPut = { x: pick.x, z: pick.z, y: pick.y };
    hopBack(pick);
    if (race?.running) stats.lap('r');               // (R in a timed lap: it goes on from that spot)
    if (stage?.reset(pick.t)) stats.stage('reset');   // (a Raadi run goes on from that spot, 5 s dearer: raadi.js)
  } finally {
    respawning = false;
  }
}

// ---------------------------------------------------------------- city map
function openMap() {
  if (mode !== 'drive' || car.inWater) return;
  bigmap.show(car);
  people.showRoster(car);
}

function closeMap() {
  bigmap?.hide();
  people?.hideRoster();
}

function insideBoundary(x, z) {
  const b = world.meta.boundary;
  let inside = false;
  for (let i = 0, j = b.length - 1; i < b.length; j = i++) {
    const [xi, zi] = b[i], [xj, zj] = b[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}

// A jump across the map (a map tap, a named spot): what the new spot brings into view goes to the graphics card before
// the car is put there, while the map and GETTING READY are still up. What was built as its part of the map loaded is
// in the scene at once (nobody drives meanwhile, so the warmer holds none of it back), and it all went to the card in
// the first drawing at the spot: in the Old Town 29 megapixels of shop-sign pages and 35 MB of the houses' models in
// one frame, 0.35 s in the test (tools/tln-spots-sweep.cjs), and Martin's Mac read 817 ms at the song festival grounds
// (29 Nov 2026). Here, a few frames' worth at a time: the shaders of what is within AHEAD_R of the spot, its pictures
// (desktops: a phone sends its own ahead, as the camera may face them, src/world/phonetex.js) and its big models.
const AHEAD_R = 800, AHEAD_PX = 3e6, AHEAD_MB = 8, AHEAD_BIG = 128 * 1024;
const aheadGeo = new WeakSet();    // models already sent this way (or by the warmer)
let dropTo = null;                 // where a jump is taking the car, while it is made ready there
const nextFrame = () => new Promise((go) => requestAnimationFrame(() => go()));
async function sendAhead(x, z) {
  const t0 = performance.now();
  // (in passes: the map keeps loading round the spot meanwhile, and what comes with it is in the scene at once too)
  // (and each pass after the map's files on their way have come: their houses, signs and props are built as they come)
  for (let pass = 0; pass < 6 && performance.now() - t0 < 5000; pass++) {
    while (world.pending() > 0 && performance.now() - t0 < 3000) await nextFrame();
    if (!(await aheadPass(x, z, t0))) break;
  }
}
const aheadSeen = new WeakSet();   // things whose shaders were made ready this way
// what within AHEAD_R of a spot is in the scene and may be drawn: its pictures that are not on the graphics card yet
// (each with a thing that shows it) and its big models not sent this way before; objs: a list for the things whose
// shaders were not made ready this way yet
function aheadFind(x, z, objs = null, R = AHEAD_R) {
  const texs = new Map(), geos = [];
  const near = (o) => {
    if (o.isInstancedMesh || o.isBatchedMesh || o.isSkinnedMesh) return true;
    const g = o.geometry;
    if (!g?.attributes?.position) return false;
    if (!g.boundingSphere) g.computeBoundingSphere();
    const c = g.boundingSphere.center, e = o.matrixWorld.elements;
    const wx = e[0] * c.x + e[4] * c.y + e[8] * c.z + e[12], wz = e[2] * c.x + e[6] * c.y + e[10] * c.z + e[14];
    const k = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[8], e[9], e[10]));
    return Math.hypot(wx - x, wz - z) - g.boundingSphere.radius * k < R;
  };
  const walk = (o) => {
    if (!o.visible) return;
    // (layers 0: held back by the warmer, which makes it ready itself)
    if ((o.isMesh || o.isPoints || o.isLine) && o.layers.mask !== 0 && near(o)) {
      if (objs && !aheadSeen.has(o)) { aheadSeen.add(o); objs.push(o); }
      for (const m of [o.material].flat()) {
        if (!m) continue;
        const look = (v) => {
          if (!v?.isTexture || v.isRenderTargetTexture || v.isVideoTexture || texs.has(v) || warmer.onCard(v)) return;
          const im = v.image;
          if (im && im.complete !== false && (im.width || im.naturalWidth) > 0) texs.set(v, o);
        };
        for (const v of Object.values(m)) look(v);
        if (m.isShaderMaterial) for (const k in m.uniforms) look(m.uniforms[k]?.value);   // (a shader's own pictures)
      }
      const g = o.geometry;
      if (g && !aheadGeo.has(g)) {
        aheadGeo.add(g);
        let n = g.index?.array?.byteLength || 0;
        for (const k in g.attributes) n += listBytes(g.attributes[k]);
        if (n >= AHEAD_BIG && g.attributes.position && !g.attributes.position.isInterleavedBufferAttribute) geos.push([g, n, o]);
      }
    }
    for (const c of o.children) walk(c);
  };
  walk(scene);
  return { texs, geos };
}
// one pass: false when it found nothing new
async function aheadPass(x, z, t0) {
  scene.updateMatrixWorld();
  const objs = [], { texs, geos } = aheadFind(x, z, objs);
  const pics = shrinker ? [] : [...texs.keys()];        // (on phones their own way: see above)
  if (!objs.length && !pics.length && !geos.length) return false;
  // shaders: built where the browser can do it on the side, then first used, before anything is drawn with them
  if (objs.length) {
    try {
      const list = { traverseVisible() {}, traverse: (f) => { for (const o of objs) f(o); } };
      for (const o of objs) onePassOf(o);       // (see-through sheets in one go before their shaders are built: src/still.js)
      const shade = warmer.shadows(objs);       // (and their shadows' programs: src/warm.js)
      await Promise.race([renderer.compileAsync(list, camera, scene).then(() => warmer.firstUse(new Set([...objs.flatMap((o) => [o.material].flat()), ...shade]))), new Promise((go) => setTimeout(go, 1500))]);
    } catch (err) { console.warn(err); }
  }
  // pictures, about AHEAD_PX a frame
  while (pics.length && performance.now() - t0 < 4000) {
    const f0 = performance.now();
    for (let px = 0; pics.length && px < AHEAD_PX && performance.now() - f0 < 12;) {
      const t = pics.pop(), im = t.image;
      if (warmer.onCard(t)) continue;
      try { sendTex(t); } catch (err) { console.warn(err); }
      px += (im.width || im.naturalWidth || 0) * (im.height || im.naturalHeight || 0);
    }
    await nextFrame();
  }
  // models over AHEAD_BIG, about AHEAD_MB a frame (see sendBuffer: three.js sends a buffer once, the first time it is drawn)
  while (geos.length && performance.now() - t0 < 5000) {
    const f0 = performance.now();
    for (let mb = 0; geos.length && mb < AHEAD_MB && performance.now() - f0 < 12;) {
      const [g, n] = geos.pop(), pos = g.attributes.position;
      try {
        for (const k in g.attributes) if (listBytes(g.attributes[k])) sendBuffer(pos, k, g.attributes[k], null, g);
        if (g.index) sendBuffer(pos, '', null, g.index, g);
      } catch (err) { console.warn(err); }
      mb += n / 1048576;
    }
    await nextFrame();
  }
  await nextFrame();
  return true;
}
// The same for a page's start, on a computer (Martin, 14 Dec 2026, Rapla: hitches that were all "graphics card or
// browser"; tools/drawn-lap.cjs). What is built while the garage is up is in the scene at once, as at a jump, and what
// the warm-up frames and the garage's view did not show went to the card in the drawing that first showed it, out on the
// road: at Rapla the bus shelters' sheet of posters, a megapixel, at a shelter that comes out of the haze half way round
// the first lap, and 14 MB of the ground's and the track's models a piece at a time. Once the garage's scene stands
// (nothing loading, queued or held back), those within AHEAD_R go the way another player's car does: one picture, or
// about CARD_MB of a model, a frame, taken by the frame itself (cardQueue), so nothing waits for it and DRIVE is not
// held. A thing gone from the scene meanwhile is left out; a model drawn before is on the card and left out too
// (three.js listens for a geometry's end from its first drawing on). A phone sends its own ahead (phonetex.js).
// At Rapla for now, where it was measured (a first lap drawn: a megapixel of pictures inside a drawing before, none
// after; the models' most in one frame 2.0 MB before, 1.0 after). A Tartu page has more waiting this way at its
// start, about 200 pictures (60 megapixels) and 60 MB of models within 800 m of the home driveway, a third of a
// gigabyte on the card at once if all of it went: ?startahead=1 tries it in any city.
// (?startahead=0: as before, for comparing)
// Every city since 17 Dec 2026 (Martin's pick of the night's ideas: a Toomemägi lap drawn with ?rich=1 sent 4.4 megapixels
// of the hand-built places' pictures inside its first drawings). Outside Rapla only what stands within START_R of the
// start, nearest first: the first seconds' drive, not the whole 800 m and a third of a gigabyte.
let startAhead = params.get('startahead') === '0';      // (true: done, or off)
const START_R = RAPLA ? AHEAD_R : 400;
let aheadCalm = 0;                // frames in a row with nothing loading or queued, before that pass
let aheadStart = null;            // what that pass found (for tests)
function cardAhead() {
  startAhead = true;
  if (shrinker || xlow) return;
  const t0 = performance.now();
  const found = aheadFind(car.x, car.z, null, START_R), geos = found.geos;
  // (nearest first: what the first seconds show goes before what the car may never turn to)
  const away = (o) => { const e = o.matrixWorld.elements; return Math.hypot(e[12] - car.x, e[14] - car.z); };
  const texs = new Map([...found.texs].sort((a, b) => away(a[1]) - away(b[1])));
  geos.sort((a, b) => away(a[2]) - away(b[2]));
  const size = listBytes;
  const live = (o) => { for (let q = o; q; q = q.parent) { if (q === scene) return true; if (!q.visible) return false; } return false; };
  const list = geos.filter(([g]) => !drawn(g));
  const px = (t) => (t.image?.width || t.image?.naturalWidth || 0) * (t.image?.height || t.image?.naturalHeight || 0);
  aheadStart = { pictures: texs.size, MP: +([...texs.keys()].reduce((n, t) => n + px(t), 0) / 1e6).toFixed(1), models: list.length, MB: +(list.reduce((n, q) => n + q[1], 0) / 1048576).toFixed(1), ms: +(performance.now() - t0).toFixed(1), mode };
  if (!texs.size && !list.length) return;
  cardQueue.push((function* () {
    try {
      for (const [t, o] of texs) {
        if (warmer.onCard(t) || !live(o)) continue;
        sendTex(t);
        yield px(t) || 1;
      }
      let n = 0;
      for (const [g, , o] of list) {
        if (drawn(g) || !live(o)) continue;       // (drawn meanwhile, or gone)
        const pos = g.attributes.position;
        for (const [k, a] of [...Object.entries(g.attributes), ['', g.index]]) {
          if (!size(a)) continue;
          if (n > 0 && n + size(a) > CARD_MB * 1048576) { n = 0; yield 4e5; }
          if (k) sendBuffer(pos, k, a, null, g); else sendBuffer(pos, '', null, a, g);
          n += size(a);
        }
      }
    } catch (err) { console.warn(err); }
  })());
}

// Drop the car where the map was tapped: on the street if the tap was on or
// next to one (facing along it, in the right-hand lane, on the deck of a bridge),
// otherwise exactly on the spot. If the spot is a building, the river or right
// beside the water, the nearest dry street is used.
// at: a named spot of the map (src/world/tln/spots.js, src/world/spots.js): its own place and heading first, its name in
// the toast; one with `go` (a track's start) is put there as that track's button does.
// The spot a page turned over by RICH · ON / OFF stood at (src/richflip.js): put there once, at the first DRIVE.
let HERE = herePose();
function hereDrop() {
  const h = HERE;
  HERE = null;
  // (once: a page loaded again later opens as ever. The page RICH · ON / OFF turns over keeps it)
  if (!params.has('rich')) try { const u = new URL(location.href); u.searchParams.delete('here'); window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash); } catch { /* stays */ }
  if (h) dropAt(h.x, h.z, { x: h.x, z: h.z, yaw: h.yaw, name: 'SAME SPOT' });
}
async function dropAt(x, z, at = null) {
  if (dropping || mode !== 'drive') return;
  if (!insideBoundary(x, z)) { hud.toast('OUTSIDE THE MAP', 1600); return; }
  raceMode?.out('map');
  stage?.teleported();
  stats.count('mapjump');
  lapMove = 'map';
  getReady();                                      // (at once: the click is answered before the map is read)
  parked.hold(smallPhone ? 20 : 8);                // (as after DRIVE)
  // a pose that is safe to drop on (see respawn.js), with the height to drop at; on a bridge, the deck
  const ok = (p) => {
    if (!p) return null;
    const y = dryLevel(p.y === undefined ? world : around(p), p);
    return y === null ? null : { ...p, y };
  };
  const onRoad = (maxD) => {
    const r = bigmap.nearestRoad(x, z, maxD);
    if (!r) return null;
    const o = Math.min(r.w / 4, 1.7);
    const px = r.x + Math.cos(r.yaw) * o, pz = r.z + Math.sin(r.yaw) * o;
    return { x: px, z: pz, yaw: r.yaw, name: r.name, y: r.e === 1 ? world.topAt(px, pz, 1) : r.e === -1 ? world.tunnelFloor?.(px, pz) : undefined };
  };
  dropping = true;
  // (the squares round the spot stay while it is read: the streaming round the car, still far off, let them go again as
  // soon as they came, and the spot read as not ready: a map spot then landed on some other street, Martin 29 Nov)
  dropHold = { x, z, r: 300 };
  try {
    await world.loadAround(x, z, 260);
    // on or next to the race track: on its centre line, facing the way the lap goes
    const tn = race.track.nearest(x, z);
    // (a track's start, Tartu's Toomemägi and Majoraadi spots: put there below as its button does, so no fallback)
    let pose = at?.go ? { x: at.x, z: at.z, yaw: at.yaw } : at ? ok({ x: at.x, z: at.z, yaw: at.yaw, name: `${at.name}${at.sub ? ` · ${at.sub}` : ''}` }) : null;
    // (a spot up on a roof, Linnahall's top: the roof checked as R checks one, inside the house's own outline)
    if (at?.y !== undefined && !at.go) {
      const y = roofLevel(world, { x: at.x, z: at.z, yaw: at.yaw, y: at.y });
      pose = y === null ? null : { x: at.x, z: at.z, yaw: at.yaw, y, name: `${at.name}${at.sub ? ` · ${at.sub}` : ''}` };
    }
    if (!pose && tn.i >= 0 && tn.d < race.track.HW[tn.i] + 15) {
      const T = race.track, i = tn.i, t = T.tan[i];
      const tx = T.P[i][0] + (T.P[(i + 1) % T.N][0] - T.P[i][0]) * tn.t, tz = T.P[i][1] + (T.P[(i + 1) % T.N][1] - T.P[i][1]) * tn.t;
      const r = bigmap.nearestRoad(tx, tz, 20);
      pose = ok({ x: tx, z: tz, yaw: Math.atan2(t[0], -t[1]), name: r?.name, y: r?.e === 1 ? world.topAt(tx, tz, 1) : undefined });
    }
    if (!pose) pose = ok(onRoad(22));
    if (!pose) pose = ok({ x, z, yaw: car.yaw });
    if (!pose) pose = ok(onRoad(250));
    if (!pose) {
      // the river, a pond or a wall all round: the nearest dry street
      pose = searchDry(world, x, z, bigmap.nearestRoad, { from: 0, to: 250 });
      if (pose) pose.name = bigmap.nearestRoad(pose.x, pose.z, 20)?.name;
    }
    if (!pose) { hud.toast('NO ROOM FOR THE CAR THERE', 1800); return; }
    if (at?.to && !at.go) pose.yaw = Math.atan2(at.to[0] - pose.x, -(at.to[1] - pose.z));   // (a named spot: facing its sight wherever it landed)
    dropTo = pose;
    await sendAhead(pose.x, pose.z);
    closeMap();
    history.length = 0;
    if (at?.go) trackStart(at.go);
    else place(pose);
    // (a named spot: GETTING READY also over the building work it queued, done in a hurry meanwhile, as when the stage
    // puts a car on its far line: Tartu's ERM spot read 37 frames over 25 ms in its first 3 s while the museum was built
    // just after GETTING READY had gone, tools/tln-spots-sweep.cjs city=tartu, 30 Nov 2026)
    if (at) getReady(true);
    hud.toast(at?.go ? `${at.name} · ${at.sub}`.toUpperCase() : pose.name ? pose.name.toUpperCase() : 'DROPPED IN', 2200);
  } finally {
    dropping = false; dropHold = null;
    dropTo = null;
  }
}

// (kept for the next visit: Martin, 14 Dec, "Remember sound off on setting in browser sessions")
function toggleSound() {
  audio.setMuted(!audio.muted);
  try { localStorage.setItem('kvissuroam.muted', audio.muted ? '1' : '0'); } catch {}
  showSound();
}
if (localStorage.getItem('kvissuroam.muted') === '1') audio.setMuted(true);
// sound on / off sits in the options panel (Martin 23 Nov: no top button needed for it)
const optSound = $('#opt-sound');
function showSound() { for (const b of optSound.children) b.classList.toggle('on', (b.dataset.sound === 'off') === audio.muted); }
showSound();
optSound.addEventListener('click', (e) => { const b = e.target.closest('[data-sound]'); if (b && (b.dataset.sound === 'off') !== audio.muted) toggleSound(); });
// notification sounds (Martin 2026-11-23): the chimes for someone joining or leaving, a lap record and a race
// call can be switched off on their own; the toasts still show. Remembered per browser.
const optNotify = $('#opt-notify');
audio.setNotify(stored('kvissuroam.notify') !== '0');
function showNotify() { for (const b of optNotify.children) b.classList.toggle('on', (b.dataset.notify === 'on') === audio.notify); }
showNotify();
optNotify.addEventListener('click', (e) => {
  const b = e.target.closest('[data-notify]');
  if (!b) return;
  b.blur();
  audio.setNotify(b.dataset.notify === 'on');
  try { localStorage.setItem('kvissuroam.notify', audio.notify ? '1' : '0'); } catch {}
  showNotify();
});

// ---- screens over the drive: the city map, the lap times and the options. Only one is open at a time.
// Their keys work from any of them: M / L / O jump straight to that screen (the same key again closes it),
// Esc goes back to the car, and from the car Esc opens the garage. R, H and G close whatever is open first.
// The driving keys (C, A / Z) wait until the car is back on screen.
const overlayOpen = () => (bigmap?.isOpen ? 'map' : board?.open ? 'laps' : !optEl.classList.contains('hidden') ? 'options' : setup.isOpen ? 'controls' : null);
function closeOverlays() { closeMap(); board?.hide(); optEl.classList.add('hidden'); setup.close(); }
function showOverlay(name) {
  const was = overlayOpen();
  closeOverlays();
  if (was === name || mode !== 'drive') return;
  if (name === 'map') openMap();
  else if (name === 'laps') board.show();
  else if (name === 'options') { optEl.classList.remove('hidden'); showGfx(true); showInput(); showKeyList(); }
  else if (name === 'controls') setup.open();
}
const unlessMap = (fn) => () => { if (!overlayOpen()) fn(); };
const closingFirst = (fn) => () => { closeOverlays(); fn(); };
input.on('KeyR', closingFirst(goLastSpot));
input.on('KeyH', closingFirst(homeHere));
input.on('Home', closingFirst(goHome));
input.on('KeyG', closingFirst(openGarage));
const toggleMap = () => showOverlay('map');
input.on('KeyM', toggleMap);
input.on('KeyT', toggleMap);
input.on('Escape', () => (overlayOpen() ? closeOverlays() : openGarage()));
input.on('KeyN', toggleSound);
input.on('KeyF', () => { if (canFull) toggleFull(); });
// V: the horn (Martin, 30 Dec 2026: "make V universal for the beep"), as long as it is held, anew at each press, for those near too
const hornGate = createHornGate();
let hornTold = false;
input.on('KeyV', unlessMap(() => {
  if (mode !== 'drive' || watch?.active) return;
  audio.horn(carId);
  hornTold = hornGate(performance.now() / 1000);
  if (hornTold) mp?.horn();
}), () => {
  audio.hornEnd();
  if (hornTold) mp?.hornEnd();
  hornTold = false;
});
// F and N in the garage and on the loading screen too (Martin, 16 Dec 2026: "is it posible to use fullscreen F and audio N
// already in garage, and even better, in the loading screen when opening game?"): the driving keys are off there, so a
// listener of its own, while they are off. A key press is a gesture that lets a page go full screen. Before this module
// runs, index.html's own listener does the same (`__fnKeys`), the sound's choice kept for when the sound starts.
window.__fnKeys = true;
addEventListener('keydown', (e) => {
  if (input.enabled || e.repeat || e.ctrlKey || e.metaKey || e.altKey || tabAside || setup.isOpen) return;
  if (e.code !== 'KeyF' && e.code !== 'KeyN') return;
  // (not typed into a box, but the garage's driver name while it is only picked: src/race/board.js lets it by)
  const box = e.target?.closest?.('input, textarea, select, [contenteditable]');
  if (box && !(box.id === 'drivername' && box.closest('.fresh') && !e.shiftKey)) return;
  e.preventDefault();
  if (e.code === 'KeyF') { if (canFull) toggleFull(); return; }
  toggleSound();
  window.__keyNote?.(audio.muted ? 'SOUND OFF · N' : 'SOUND ON · N');
});
input.on('KeyL', () => showOverlay('laps'));
// A / Z: one gear up / down by hand; the automatic takes over again at the shift point (with the MANUAL gearbox, the
// lever: see gearBy)
const shiftBy = (dir) => unlessMap(() => {
  if (mode !== 'drive' || board.open || input.wasd) return;
  gearBy(dir);
});
// Options (O): WASD driving, which turns the A / Z gear keys off. Off by default; remembered per browser.
const optEl = $('#options'), optKeys = $('#opt-keys');
let wasdSaved = false;
try { wasdSaved = localStorage.getItem('kvissuroam.wasd') === '1'; } catch {}
input.setWasd(wasdSaved);
const showKeys = () => { for (const b of optKeys.children) b.classList.toggle('on', (b.dataset.keys === 'wasd') === input.wasd); showKeyList(); };
// Each section of the options folds open and shut by its title (Martin 2026-11-27: "make them expandable on both
// showing initially only the titles, perhaps remember what i had open"): all shut at first, and which are open is
// remembered per browser (kvissuroam.optopen: the sections' names). Phones have SOUND and GRAPHICS only.
const optOpen = new Set((stored('kvissuroam.optopen') || '').split(',').filter(Boolean));
function showSections() {
  for (const s of optEl.querySelectorAll('.optsec')) {
    const on = optOpen.has(s.dataset.sec);
    s.classList.toggle('open', on);
    s.firstElementChild.setAttribute('aria-expanded', on ? 'true' : 'false');
  }
}
optEl.addEventListener('click', (e) => {
  const h = e.target.closest('.opthead');
  if (!h) return;
  const k = h.parentNode.dataset.sec;
  if (optOpen.has(k)) optOpen.delete(k); else optOpen.add(k);
  try { localStorage.setItem('kvissuroam.optopen', [...optOpen].join(',')); } catch {}
  showSections();
  showKeyList();
});
// KEYBOARD (desktop): every key and what it does, for the keys chosen in CONTROLS and the car driven (src/keylist.js);
// written only while that section is open, and only when it changed
const MORE_CAMS = params.get('cams') !== '0';   // (C's views from the car: see VIEWS)
const keyListEl = $('#opt-keylist');
let keyListShown = '';
function showKeyList() {
  if (isTouch || !keyListEl || !optOpen.has('keys') || optEl.classList.contains('hidden')) return;
  const html = keyListHtml({ wasd: input.wasd, manual: manualBox, drag: DRAG && (DRAG_COURSE.choose ? 'three' : true), boost: !!car?.spec.thrusters, fans: !!car?.spec.fanDown, full: canFull, cams: MORE_CAMS });
  if (html !== keyListShown) keyListEl.innerHTML = keyListShown = html;
}
showSections();
showKeys();
optKeys.addEventListener('click', (e) => {
  const b = e.target.closest('[data-keys]');
  if (!b) return;
  b.blur();                      // (so Space and the arrows drive again instead of pressing the button)
  const on = b.dataset.keys === 'wasd';
  if (on === input.wasd) return;
  input.setWasd(on);
  try { localStorage.setItem('kvissuroam.wasd', on ? '1' : '0'); } catch {}
  showKeys();
  fitBox();
  hud.toast(on ? (car?.hand ? 'WASD DRIVING · E / Q SHIFT GEARS' : 'WASD DRIVING · AUTOMATIC GEARBOX') : 'ARROWS DRIVE · A / Z SHIFT GEARS', 2200);
});
// GEARBOX: AUTOMATIC or MANUAL (see manualBox)
const optBox = $('#opt-box');
const showBox = () => { for (const b of optBox.children) b.classList.toggle('on', (b.dataset.box === 'manual') === manualBox); };
showBox();
function setBox(on) {
  if (on === manualBox) return;
  manualBox = on;
  try { localStorage.setItem('kvissuroam.gearbox', on ? 'manual' : 'auto'); } catch {}
  fitBox();
  showBox(); showKeyList();
  const up = input.wasd ? 'E / Q' : 'A / Z';
  hud.toast(!on ? 'AUTOMATIC GEARBOX' : car?.hand ? `MANUAL GEARBOX · ${up} · R N 1 2 …` : 'MANUAL GEARBOX · THIS CAR STAYS AUTOMATIC WITH WASD', 2400);
}
optBox.addEventListener('click', (e) => {
  const b = e.target.closest('[data-box]');
  if (!b) return;
  b.blur();
  setBox(b.dataset.box === 'manual');
});
// K flips the gearbox between AUTOMATIC and MANUAL from the road too (Martin 6 Dec 2026: "any keyboard shortcut for the
// manual option?"); desktop only, as the option. The drag strip's lever stays its own (gearBy asks it first).
input.on('KeyK', () => { if (!isTouch) setBox(!manualBox); });
// PEDALS ON THE SCREEN: only on a computer whose screen can be touched (src/touch.js)
touchChoice({ box: $('#opt-touch'), view: renderer.domElement, driving: () => mode === 'drive', toast: (t, ms) => hud?.toast(t, ms) });
// Tyre squeal: the modelled squeal of public/tyre-worklet.js (B) is the only one since Martin 2026-11-23 took the
// A/B choice out of the options; ?squeal=note still brings the held note of src/audio-tyres.js back for comparing.
audio.setSquealKind(params.get('squeal') === 'note' ? 'note' : 'real');
// Tyres (Martin 2026-11-23): road or gravel on every car, picked in the garage, by the tyre icon beside the
// gear on the dial, or Y. Switched on the fly, even on the start lights or mid time attack. Starting the Raadi
// stage fits gravel tyres and a Toomemägi race road tyres; whatever is on stays on after a lap, race or stage.
// Remembered per browser; ?tyres=gravel or ?tyres=road sets it.
let tyres = stored('kvissuroam.tyres') === 'gravel' ? 'gravel' : 'road';
if (params.get('tyres') === 'gravel' || params.get('tyres') === 'road') tyres = params.get('tyres');
const tyreBtn = document.createElement('button');
tyreBtn.id = 'tyrebtn';
tyreBtn.dataset.act = 'tyres';
tyreBtn.title = 'Road or gravel tyres, for every car (Y while driving)';
const showTyres = () => {
  tyreBtn.innerHTML = `${tyreIcon(tyres)}<span><small>TYRES</small>${tyres === 'gravel' ? 'GRAVEL' : 'ROAD'}</span>`;
  tyreBtn.className = tyres;
  hud?.setTyres(tyres);
};
// every change shows a small, clean, borderless note (Martin 2026-11-23), over the drive and the garage alike
const tyreToast = document.createElement('div');
tyreToast.id = 'tyretoast';
document.body.appendChild(tyreToast);
let tyreToastT = 0, tyreHint = false;   // (tyreHint: the note up is the rallycross's reminder, tyreNag)
function setTyres(k) {
  k = k === 'gravel' ? 'gravel' : 'road';
  const changed = k !== tyres;
  tyres = k;
  if (car) car.tyres = tyres;
  try { localStorage.setItem('kvissuroam.tyres', tyres); } catch {}
  showTyres();
  // (not in the garage: its TYRES button already says it, and the note sat over DRIVE; Martin 23 Nov)
  if (!changed || mode !== 'drive') return;
  tyreHint = false;
  tyreToast.innerHTML = `${tyreIcon(tyres)}<span>Tyres changed to: <b>${tyres}</b></span>`;
  tyreToast.className = `show ${tyres}`;
  clearTimeout(tyreToastT);
  tyreToastT = setTimeout(() => tyreToast.classList.remove('show'), 1600);
}
const tyreSwap = () => { if (mode === 'drive') setTyres(tyres === 'gravel' ? 'road' : 'gravel'); };
input.on('KeyY', tyreSwap);
input.on('Tab', tyreSwap);   // (Tab as well as Y, Martin 12 Dec 2026)
// On a rallycross lap the tyre icon pulses while the tyres on are not the ground's, and once they have been wrong for 2 s a note in the tyre change's own
// place and look says so for 5 s, once a time (Martin 10 Dec 2026; the rule is src/race/tyrenag.js). It goes sooner when the tyres or the ground put it
// right, and a change of tyres puts its own note there. Kept short (Martin 29 Dec 2026: "shorten the pill length a bit"). Which tyres a city's lap never asks for:
// Rapla's SUPERMOTO is a gravel lap with a bridge and a strip of tarmac on it (Martin 16 Dec 2026), and Biķernieki's pale half is so firm that road tyres
// hold more on it too (src/race/bikrxgrip.js), but for the speedway's shale.
const TYRE_HINT_FOR = 5000, TYRE_NEVER = RAPLA ? 'road' : RIGA ? 'gravel' : null;
const tyreRule = createTyreNag();
let tyreNagOn = null;
function tyreNag(on, surf, never = TYRE_NEVER) {
  const r = tyreRule.step(performance.now(), on, surf, tyres, never), nag = r.nag;
  if (r.changed) {
    tyreNagOn = nag; hud?.nagTyres(nag);
    if (tyreHint) { tyreHint = false; tyreToast.classList.remove('show', 'hint'); clearTimeout(tyreToastT); }
  }
  if (r.say && mode === 'drive') {
    tyreHint = true;
    tyreToast.innerHTML = `${tyreIcon(nag)}<span>${nag === 'gravel' ? 'On gravel' : 'On tarmac'}: ${isTouch ? 'tap' : 'Y'} for <b>${nag}</b> tyres</span>`;
    tyreToast.className = `show hint ${nag}`;
    clearTimeout(tyreToastT);
    tyreToastT = setTimeout(() => { tyreHint = false; tyreToast.classList.remove('show', 'hint'); }, TYRE_HINT_FOR);
  }
}
// (while the reminder shows, Enter or a click / tap on it changes the tyres too; Martin 10 Dec 2026: "a nice intuitive
// usability touch to those who care", so the note does not say so)
function tyreHintTake() {
  if (!tyreHint || mode !== 'drive' || !tyreNagOn) return false;
  setTyres(tyreNagOn);
  return true;
}
tyreToast.addEventListener('click', () => tyreHintTake());
addEventListener('keydown', (e) => {
  if (!tyreHint || e.repeat || (e.code !== 'Enter' && e.code !== 'NumpadEnter') || e.ctrlKey || e.metaKey || e.altKey || overlayOpen()) return;
  if (e.target?.closest?.('input, textarea, select, [contenteditable]')) return;
  if (tyreHintTake()) e.preventDefault();
});
// A fan car's suction fans (spec.fanDown) can be switched off (Martin 25 Nov: "make the fan icon clickable and you
// can toggle fan off and on. When off then use those dynamics in car handling as well"): the fan in the rev
// counter is the switch, U the key. Off, the tyres carry the car's weight alone (physics.js), the whir runs down
// and no dust is raised. Not remembered: every visit starts with them on.
let fansOff = false;
function setFans(off) {
  if (!car?.spec.fanDown) return;
  fansOff = !!off;
  car.fanOff = fansOff;
  if (mode !== 'drive') return;
  tyreToast.innerHTML = `<span>Suction fans: <b>${fansOff ? 'off' : 'on'}</b></span>`;
  tyreToast.className = `show ${fansOff ? 'gravel' : 'road'}`;
  clearTimeout(tyreToastT);
  tyreToastT = setTimeout(() => tyreToast.classList.remove('show'), 1600);
}
input.on('KeyU', () => { if (mode === 'drive') setFans(!fansOff); });
// Driving anywhere, onto a circuit too, keeps whatever is on. Only an explicit jump with the in-game
// TOOMEMÄGI / RAADI buttons fits that circuit's tyres (road / gravel), once the car is down there and
// GETTING READY is gone (Martin 2026-11-23).
let tyrePending = null;
function tyreDefaults() {
  if (!tyrePending || mode !== 'drive' || readyOn || performance.now() - tyrePending.t < 250) return;
  setTyres(tyrePending.k);
  tyrePending = null;
}
// Graphics: AUTO follows the frame rate; HIGH / MEDIUM / LOW fix a level. Remembered per browser.
const gfxNames = (i) => (i < 0 ? '?q=low' : `${i + 1} of ${gfx.levels.length}`);
let gfxShown = 0;
// (the card's time as near as it is known: a timer that has been found to read too long is put right by how much, src/cardtrust.js)
const cardSays = () => (gpuTimer.ms == null ? '' : cardTrust.ratio > 1 ? `, graphics card about ${cardTrust.fair(gpuTimer.ms).toFixed(1)} (its timer says ${gpuTimer.ms.toFixed(1)}, ${cardTrust.ratio.toFixed(2)} times too long)` : `, graphics card ${gpuTimer.ms.toFixed(1)}`);
function showGfx(force) {
  const now = performance.now();
  if (!force && now - gfxShown < 500) return;
  gfxShown = now;
  for (const b of $('#opt-gfx').children) b.classList.toggle('on', b.dataset.gfx === gfx.mode);
  showWhole();
  for (const b of $('#opt-pace').children) { b.classList.toggle('on', b.dataset.pace === steadyPace.choice); b.classList.toggle('hidden', !steadyPace.can(b.dataset.pace)); }
  const l = gfx.levels[gfx.level];
  const m = gfx.meter;
  const fps = `${Math.round(1000 / m.frame)} FPS (game code ${m.js.toFixed(1)} [drawing ${part.draw.toFixed(1)}, building ${part.build.toFixed(1)}]${cardSays()} of ${m.frame.toFixed(1)} ms; late frames ${m.late}/2 s, longest ${Math.round(m.worst)} ms${lag.ms > m.frame * 2.5 ? `; picture ${Math.round(lag.ms)} ms behind` : ''})${hitches.line ? ` · ${hitches.line}` : ''}${cardFrames.line ? ` · ${cardFrames.line}` : ''}${holdLine() ? ` · ${holdLine()}` : ''}${look?.scale < 1 ? ` · the frame ${Math.round(look.scale * 100)} % as sharp, the card's pixels at their limit` : ''}${look?.whole > 0 ? ` · ${look.whole < 1 ? 'the frame larger' : 'the frame as large as the screen'}, the card has the time for it` : ''}`;
  $('#opt-gfxnow').textContent = gfx.mode === 'locked' ? `Fixed low by ?q=low · ${fps}`
    : `Now: level ${gfxNames(gfx.level)} · ${fps}${l ? ` · ${Math.round(l.dpr * 100)}% sharpness, ${l.shadow ? 'shadows' : gfx.eager ? 'no shadows (on at the next start or garage)' : 'no shadows'}` : ''}${gfx.mode === 'auto' && !gfx.auto ? ' · auto off in test runs' : ''}${gfx.cap != null && gfx.mode === 'auto' ? ` · kept at ${gfx.cap + 1} or lower after the game closed itself` : ''}${liteWhy ? ` · light mode (${liteWhy})` : ''}${xlow ? ` · simple ground, no edge smoothing (${xlow})` : ''}${gfx.capped ? ` · held at ${Math.round(gfx.capped)} FPS by the browser or the system (battery saver?): less detail would not make it faster` : ''}${steadyPace.line(paceBase) ? ` · ${steadyPace.line(paceBase)}` : ''}`;
}
document.getElementById('opt-pace').addEventListener('click', (e) => {
  const b = e.target.closest('[data-pace]');
  if (!b) return;
  steadyPace.set(b.dataset.pace);
  b.blur();
  showGfx(true);
  hud.toast(`FRAME RATE ${b.dataset.pace === 'auto' || b.dataset.pace === 'full' ? b.dataset.pace.toUpperCase() : `${steadyPace.even(b.dataset.pace) ? 'STEADY' : 'AT MOST'} ${b.dataset.pace}`}`, 1600);
});
// HIGH picked on a page that started without the whole look: the look's programs and pieces are made as a page starts, so it comes with a page loaded again, when the player presses for it, never
// by itself in the middle of a drive (src/highword.js). In the garage nothing is lost by it; from the road the car comes back to where it stood
const lookWaits = () => gfx.mode === 'high' && !gpu.software && !isTouch && (!!PLAIN_WHY || !!xlow && !params.has('xlow'));
function showWhole() { $('#opt-whole').classList.toggle('hidden', !lookWaits()); }
$('#opt-whole button').addEventListener('click', () => {
  highPicked();
  try { localStorage.removeItem(PLAIN_KEY); } catch { /* kept */ }
  const u = new URL(location.href);
  u.searchParams.set('city', CITY);
  if (mode === 'drive' && !car.inWater) u.searchParams.set('here', `${car.x.toFixed(1)},${car.z.toFixed(1)},${car.yaw.toFixed(3)}`);
  goPage(u.pathname + u.search + u.hash);
});
// HIGH did not do well the last time: said once, on the road, where the toasts are seen
let gaveSaid = !GAVE_WAY;
function sayHighGave() {
  if (gaveSaid) return;
  gaveSaid = true;
  // (once DRIVE's bar is gone and the road stands open)
  const say = () => driveBarUp || mode !== 'drive' ? void setTimeout(say, 1000) : hud.toast(`${GAVE_WAY === 'slow' ? 'HIGH RAN SLOWLY' : 'THE GAME STOPPED ON HIGH'} LAST TIME · GRAPHICS ARE ON AUTO`, 6000);
  setTimeout(say, 2500);
}
// (a picture of a drive on HIGH, for how the next visit opens; not the first seconds after DRIVE, which bring the city in, nor what a battery saver holds back)
function highDrive(ms) {
  if (gfx.mode !== 'high' || isTouch || mode !== 'drive' || barOrGhost() || readyOn || document.hidden || settle > 0 || still || bigmap?.isOpen || weighing()) return;
  if (performance.now() - Math.max(driveT, openT, placedAt) > 10000 && world.ready(car.x, car.z)) highFrame(ms, Math.min(+steadyPace.choice || 1e3, saver?.fps || 1e3) % 1e3);
}
document.getElementById('opt-gfx').addEventListener('click', (e) => {
  const b = e.target.closest('[data-gfx]');
  if (!b) return;
  gfx.setMode(b.dataset.gfx);
  // (HIGH asked for: the richer look again from the next page, if a lost card had put it aside: src/city.js PLAIN_WHY)
  if (b.dataset.gfx === 'high') try { localStorage.removeItem(PLAIN_KEY); } catch { /* kept */ }
  highPicked();
  b.blur();
  showGfx(true);
  hud.toast(`GRAPHICS ${b.dataset.gfx.toUpperCase()}`, 1600);
});
if (gpu.software) {
  const el = $('#opt-gpu');
  // (a yellow ! on the GRAPHICS title while that section is shut, so the warning in it is not missed)
  optEl.querySelector('[data-sec="gfx"] .opthead')?.insertAdjacentHTML('beforeend', '<span class="warnmark" title="The graphics card is not in use">!</span>');
  el.textContent = gpu.brave
    ? 'Your browser is drawing the game without the graphics card, so it runs slowly. In Brave: Settings → System → turn on "Use graphics acceleration when available", then restart Brave.'
    : 'Your browser is drawing the game without the graphics card, so it runs slowly. Turn on hardware (graphics) acceleration in the browser settings and restart it.';
  el.classList.remove('hidden');
}
const toggleOptions = () => showOverlay('options');
// A tap or click anywhere outside the open OPTIONS panel closes it, like CLOSE (Martin 2026-11-23). That tap
// does nothing else: it is stopped here, before the pedals, the HUD buttons or the map see it, and the click
// that follows it is eaten too. The OPTIONS button itself still toggles the panel shut as before.
let eatClickUntil = 0;
window.addEventListener('pointerdown', (e) => {
  eatClickUntil = 0; // a new tap is never eaten for the one before
  if (optEl.classList.contains('hidden') || optEl.contains(e.target) || e.target.closest?.('[data-act="options"]')) return;
  optEl.classList.add('hidden');
  eatClickUntil = performance.now() + 700;
  e.preventDefault();
  e.stopPropagation();
}, { capture: true });
for (const ev of ['click', 'touchstart']) {
  window.addEventListener(ev, (e) => {
    if (performance.now() > eatClickUntil) return;
    if (ev === 'click') eatClickUntil = 0;
    if (e.cancelable) e.preventDefault();
    e.stopPropagation();
  }, { capture: true, passive: false });
}
input.on('KeyO', toggleOptions);
input.on('Digit1', () => raceMode?.act());
input.on('Numpad1', () => raceMode?.act());
input.on('KeyA', shiftBy(1));
input.on('KeyZ', shiftBy(-1));
// the drag strip (src/race/drag.js): P practice, Backspace off the line (its gears with WASD: below)
if (DRAG) {
  // (off the line: onto it, and the practice starts there by itself, Martin 2 Dec 2026)
  input.on('KeyP', () => {
    if (mode !== 'drive' || !drag || drag.practice() !== 'off') return;
    if (drag.again() || drag.lineAgain() || goDrag()) drag.soon();
  });
  input.on('Backspace', () => { if (mode === 'drive') drag?.leave(); });
  // (Enter on the race's outcome card: REMATCH; on the other driver's rematch question: ACCEPT, Martin 8 Dec 2026. Its
  // own listener, not the driving keys', so it works while the race's replay plays too; not while a screen is open over
  // the road or a field is typed in)
  addEventListener('keydown', (e) => {
    if (e.repeat || (e.code !== 'Enter' && e.code !== 'NumpadEnter') || e.ctrlKey || e.metaKey || e.altKey || mode !== 'drive' || overlayOpen()) return;
    if (e.target?.closest?.('input, textarea, select, [contenteditable]')) return;
    if (drag?.enter()) e.preventDefault();
  });
}
// with WASD driving the gears of a lever (the drag strip's, the MANUAL gearbox's) are E and Q (A steers there; Q, BOOST's
// key, is read before the key list so it shifts down; a car with thrusters keeps the automatic then, see fitBox)
addEventListener('keydown', (e) => {
  if (e.repeat || drone?.flying || (e.code !== 'KeyE' && e.code !== 'KeyQ') || !input.wasd || mode !== 'drive' || !(drag?.stick || car?.hand) || board.open || overlayOpen()) return;
  if (e.target?.closest?.('input, textarea, select, [contenteditable]')) return;      // (typed, in the sliders' search box: src/tune.js)
  gearBy(e.code === 'KeyE' ? 1 : -1);
  e.preventDefault();
}, true);

// ---- controllers: the buttons do what the keys do (gears work in WASD mode too: a pad has no A key
// to clash with), the garage can be driven with the d-pad or the stick, and the options pick the input
const padDrive = (fn) => () => { if (mode === 'drive' && !setup.isOpen) fn(); };
pads.on('gearUp', padDrive(unlessMap(() => { if (!board.open) gearBy(1); })));
pads.on('gearDown', padDrive(unlessMap(() => { if (!board.open) gearBy(-1); })));
pads.on('view', padDrive(() => input.press('KeyC')));
pads.on('reset', padDrive(() => input.press('KeyR')));
pads.on('home', padDrive(() => input.press('KeyH')));
pads.on('map', padDrive(() => input.press('KeyM')));
pads.on('laps', padDrive(() => input.press('KeyL')));
pads.on('options', padDrive(() => input.press('KeyO')));
pads.on('garage', padDrive(() => input.press('KeyG')));
// in the garage: d-pad left / right picks the car, up / down the group, A (or Menu) drives; B or View
// opens the lap times. With the lap times open, B closes them.
pads.on('button', (gp, i) => {
  if (setup.isOpen || gp.mapping !== 'standard') return;
  if (mode === 'drive' && board?.open && i === 1) { board.hide(); return; }
  if (mode !== 'menu') return;
  if (board?.open) { if (i === 1 || i === 0) board.hide(); return; }
  if (i === 15) garage.step(1);
  else if (i === 14) garage.step(-1);
  else if (i === 13) garage.slide(1);
  else if (i === 12) garage.slide(-1);
  else if (i === 0 || i === 9) startDriving();
  else if (i === 8) board.show();
});
let stickNav = 0;                // the stick's last direction in the garage (one step per push)
function padMenu() {
  const a = pads.active;
  if (!a || mode !== 'menu' || board?.open || setup.isOpen) { stickNav = 0; return; }
  const x = a.gp.axes[0] || 0, y = a.gp.axes[1] || 0;
  const d = Math.abs(x) > 0.6 ? (x > 0 ? 1 : 2) : a.gp.mapping === 'standard' && Math.abs(y) > 0.6 ? (y > 0 ? 3 : 4) : 0;
  if (d && d !== stickNav) { if (d < 3) garage.step(d === 1 ? 1 : -1); else garage.slide(d === 3 ? 1 : -1); }
  stickNav = d;
}
const setup = createSetup({ pads, toast: (t, ms) => hud?.toast(t, ms), onClose: () => { showInput(); showHints(); } });
const optInput = $('#opt-input');
function showInput() {
  if (!optInput) return;
  for (const b of optInput.children) b.classList.toggle('on', b.dataset.input === pads.mode);
  const n = pads.connected;
  $('#opt-inputnow').textContent = n ? `${n} controller${n > 1 ? 's' : ''} connected${pads.active ? ' · driving with it now' : ''}` : 'No controller connected. Plug one in and press a button on it.';
}
optInput?.addEventListener('click', (e) => {
  const b = e.target.closest('[data-input]');
  if (!b) return;
  b.blur();
  pads.setMode(b.dataset.input);
  showInput();
  hud.toast(pads.mode === 'kb' ? 'KEYBOARD DRIVES' : pads.mode === 'pad' ? 'CONTROLLER DRIVES' : 'AUTO · WHATEVER YOU TOUCHED LAST DRIVES', 2000);
});
$('#opt-setup')?.addEventListener('click', (e) => { e.currentTarget.blur(); showOverlay('controls'); });
// the hint line in the garage names the controller's buttons while a controller is in use
const keysHint = $('#menu .keys');
const keysText = keysHint?.textContent || '';
function showHints() {
  if (!keysHint) return;
  const a = pads.active;
  if (!a) { keysHint.textContent = keysText; return; }
  const { gp, prof } = a, n = (k) => buttonName(gp, prof.btn[k]);
  const src = (p) => (!p ? 'not set' : p.src.t === 'b' ? buttonName(gp, p.src.i) : `axis ${p.src.i + 1}`);
  keysHint.textContent = `${prof.kind === 'wheel' ? 'Wheel steers' : 'Left stick steers'} · ${src(prof.thr)} throttle · ${src(prof.brk)} brake · ${n('handbrake')} handbrake · ${n('gearUp')} / ${n('gearDown')} gear up / down · ${n('look')} look back · ${n('view')} drone view · ${n('reset')} last spot · ${n('map')} map · ${n('options')} options${gp.mapping === 'standard' ? ' · d-pad picks the car' : ''}`;
}
pads.onChange(() => { showHints(); showInput(); });
// pedal bars by the rev counter (a controller whose profile has them on: wheels by default)
let pedalsEl = null;
function showPedals() {
  const a = ctl === pads.state && mode === 'drive' ? pads.active : null;
  const on = !!a?.prof.bars;
  if (!pedalsEl) {
    if (!on) return;
    pedalsEl = document.createElement('div');
    pedalsEl.id = 'pedals';
    pedalsEl.innerHTML = '<div class="brk"><i></i></div><div class="thr"><i></i></div>';
    $('#tach').appendChild(pedalsEl);
  }
  pedalsEl.classList.toggle('hidden', !on);
  if (!on) return;
  pedalsEl.children[0].firstChild.style.height = `${pads.state.down * 100}%`;
  pedalsEl.children[1].firstChild.style.height = `${pads.state.up * 100}%`;
}
// C: the chase camera or a drone following the car from above
let droneYaw = 0;
const droneDir = new THREE.Vector2(0, -1);   // the car's travel direction, averaged (x, z)
// (and since 14 Dec 2026 in Rapla, Martin: "more camera angles to be toggled under C. first is the current one, then a closer
// follow angle than the current one, then bonnet? and then front of car without other things visible": CLOSE, BONNET and
// BUMPER between the chase camera and the drone; the eyes on the car itself from its own shape, src/carcams.js; in every
// city since 15 Dec 2026 (his "as a general thing everywhere"), ?cams=0 is the page without; MORE_CAMS is set over the key list)
// (a phone: chase, close and bumper on a CAMERA button in the top bar, where MAP was; the minimap opens the map. Martin,
// 14 Dec: "Add a camera toggle on mobile. Add instead of the map options button. Map can anyway be opened when clicking on
// it. On mobile use regular chase, close chase and bumper view")
const VIEWS = !MORE_CAMS ? ['chase', 'drone'] : isTouch ? ['chase', 'close', 'bumper'] : ['chase', 'close', 'bonnet', 'bumper', 'drone'];
// (every page starts in CLOSE, computers too, until the player picks another view, which is kept: Martin, 17 Dec, "switch
// the default camera look to close chase everywhere and for everybody. Once it has been done, people can start changing
// it again with their option kept in memory of browser". So the choice is kept under a new key, `kvissuroam.view2`, and
// what the old key held is let go once: everybody starts in CLOSE after that release. Before, phones alone started in
// CLOSE, Martin 14 Dec: "perhaps make the closer chase cam default on phones?")
const VIEW_KEY = 'kvissuroam.view2';
try { localStorage.removeItem('kvissuroam.view'); } catch {}
let camView = VIEWS.includes(localStorage.getItem(VIEW_KEY)) ? localStorage.getItem(VIEW_KEY) : VIEWS.includes('close') ? 'close' : 'chase';
const carCams = createCarCams();
const camBtn = MORE_CAMS && isTouch ? document.querySelector('#topbar [data-act="map"]') : null;
const showCamBtn = () => { if (camBtn) camBtn.querySelector('small').textContent = camView.toUpperCase(); };
if (camBtn) {
  camBtn.dataset.act = 'cam'; camBtn.title = 'Camera: chase, close, bumper';
  camBtn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8.5h4l1.6-2.5h6.8L17 8.5h4v10H3z"/><circle cx="12" cy="13.3" r="3.4"/></svg><small></small>';
  showCamBtn();
}
function nextView() {
  if (drone?.on) { drone.land(); return; }      // (a controller's button; the key itself never comes here from the drone)
  if (sideCam.side) { sideCam.off(); return; }   // (from a side view C goes back to the one it left)
  camView = VIEWS[(VIEWS.indexOf(camView) + 1) % VIEWS.length];
  if (camView === 'drone') { droneYaw = camYaw; droneDir.set(Math.sin(camYaw), -Math.cos(camYaw)); }
  try { localStorage.setItem(VIEW_KEY, camView); } catch {}
  showCamBtn();
}
input.on('KeyC', unlessMap(nextView));
// 7: the drone, a computer's (src/drone.js). It goes up from a car that is nobody's just then: not in a race, on a stage or a drag run, on a
// lift, under a roof; a lap that is driven is not lost to a key pressed by mistake, one that stands ends.
drone = isTouch ? null : createDrone({ root: $('#hud'), canvas: renderer.domElement, input, busy: () => !!overlayOpen(), may: droneMay, fade: setFlyFade, note: (t) => hud.note(t, 4500),
  open: () => around(car) === world, shot: () => mode === 'drive' && !readyOn && !driveBarUp && !dropping && !respawning && !flyIn && !watch?.active && !carTaken(),
  // (0: anywhere but in a race's or a run's own hands; a lap that is driven is not braked for a key pressed by mistake)
  scene: sceneMay, sun: () => sunWay, sees: () => Math.min(hazeEnd, quality.far), marks: () => SPOTS.map((s) => ({ x: s.to[0], z: s.to[1] })), probe: (s, far) => (sceneProbe ||= createProbe(renderer, SCENE_T0, sceneDraw, () => model?.group))(s, far),
  cars: () => mp?.bodies(), parked: () => parked?.bodies,          // (what its long lens may be sharp at)
  started: () => { sideCam.off(); if (!onLap()) return; race?.cancel('LAP CANCELLED'); rx?.teleported(); velo?.teleported(); speedLap?.teleported(); driftRuns?.off(); },
  landed: () => { camSnap = true; },
  // (from far off the parked cars, litter, fences and fine forms near the car had gone and came back before one's eyes for a second; Martin, 29 Dec 2026:
  // "check that no regression with this with loading objects etc when coming back to the car")
  settle: () => getReady(true, 3000), settling: () => readyOn > 0 });
const onLap = () => !!(race?.running || rx?.running || velo?.running || speedLap?.running || driftRuns?.armed);
const carTaken = () => !!(raceMode?.holding || raceMode?.pin || stage?.pin || (drag && drag.phase !== 'off' && drag.phase !== 'done'));
function droneMay() {
  if (mode !== 'drive' || readyOn || driveBarUp || dropping || respawning || flyIn || watch?.active || !world.ready(car.x, car.z)) return false;
  let why = '';
  if (raceMode?.holding || raceMode?.pin || raceMode?.ghost) why = 'NO DRONE DURING A RACE';
  else if (stageBusy() || stage?.pin || stage?.running) why = 'NO DRONE ON A STAGE RUN';
  else if (drag && drag.phase !== 'off' && drag.phase !== 'done') why = 'NO DRONE ON THE DRAG STRIP';
  else if (tower?.lift.carried() || teletorn?.lift?.lapOn() || skywheel?.carried() || raketti?.carried() || car.airborne || car.crash || car.rocket?.flight) why = 'NO DRONE JUST NOW';
  else if (onLap() && car.vx * car.vx + car.vy * car.vy > 9) why = 'STOP FIRST: THE DRONE ENDS YOUR LAP';
  else if (around(car) !== world || world.ceilAt(car.x, car.z, car.y + 0.3) < Infinity) why = 'NO ROOM FOR THE DRONE UNDER A ROOF';
  if (why) hud.note(why, 1800);
  return !why;
}
// (one shot drawn small in the dark, the sun's shadow and the forms of the trees as they stand)
let sceneProbe = null;
const sceneDraw = (cam) => {
  const auto = renderer.shadowMap.autoUpdate;
  renderer.shadowMap.autoUpdate = false;
  cam.far = Math.max(camera.far, scene.fog?.far || 0, 400); cam.updateProjectionMatrix();
  sky.position.copy(cam.position); sky.updateMatrixWorld();
  try { onePass(scene); haze.begin(cam, scene.fog); renderer.render(scene, cam); } finally { haze.end(); renderer.shadowMap.autoUpdate = auto; sky.position.copy(camera.position); }
};
function sceneMay() {
  if (mode !== 'drive' || readyOn || driveBarUp || dropping || respawning || flyIn || watch?.active || !world.ready(car.x, car.z)) return false;
  let why = '';
  if (carTaken() || raceMode?.ghost) why = 'NO DRONE DURING A RACE';
  else if (stageBusy() || stage?.running) why = 'NO DRONE ON A STAGE RUN';
  else if (tower?.lift.carried() || teletorn?.lift?.lapOn() || skywheel?.carried() || raketti?.carried() || car.airborne || car.crash || car.rocket?.flight) why = 'NO DRONE JUST NOW';
  else if (onLap() && car.vx * car.vx + car.vy * car.vy > 9) why = 'STOP FIRST: YOU ARE ON A LAP';
  else if (around(car) !== world || world.ceilAt(car.x, car.z, car.y + 0.3) < Infinity) why = 'NO SCENIC SHOT UNDER A ROOF';
  if (why) hud.note(why, 1800);
  return !why;
}
if (drone) {
  const scenic = unlessMap(() => { sideCam.off(); drone.scenic(world, car); });
  const up = unlessMap(() => drone.start(world, car, camYaw));
  // 8 from the car: the shot as it was fixed last in this visit
  const again = unlessMap(() => { if (mode !== 'drive') return; if (drone.shot) drone.again(world, car); else hud.note('7 FLIES THE DRONE, THEN 8 LETS IT FOLLOW', 2400); });
  // 9 from the car: the camera where it was left standing last
  const back = unlessMap(() => { if (mode !== 'drive') return; if (drone.spot) drone.backTo(world, car); else hud.note('7 FLIES THE DRONE, THEN 9 LEAVES IT THERE', 2400); });
  for (const pad of ['Digit', 'Numpad']) { input.on(pad + 7, up); input.on(pad + 8, again); input.on(pad + 9, back); input.on(pad + 0, scenic); }
  input.on('KeyD', unlessMap(() => { if (!input.wasd) drone.start(world, car, camYaw); }));
}
// (what a race, a stage or a drag run takes the car for brings the view back to it)
function droneFrame(dt, rawDt) {
  if (drone.on && carTaken()) drone.land(true);
  if (drone.frame(dt, rawDt, car, camera, camLook, camY)) { eyeOn = false; tunnel = 0; }
}
let closeMix = camView === 'close' ? 1 : 0;   // 0 = the chase camera's distance, 1 = CLOSE's; eased
let eyeOn = false;                            // a view from the car itself (BONNET, BUMPER) placed the camera this frame
// 0 = chase, 1 = drone; slides between them in VIEW_BLEND seconds when C is pressed. Both rigs are worked
// out around the car every frame and the camera is placed between them, so it never trails the car.
const VIEW_BLEND = 0.8;
let droneMix = camView === 'drone' ? 1 : 0;
// 5 and 6: the car from its left and from its right side (src/sidecam.js); the same key again, or C, goes back to
// the view that was on
const sideCam = createSideCam(() => world);
for (const [code, side] of [['Digit5', -1], ['Numpad5', -1], ['Digit6', 1], ['Numpad6', 1]]) input.on(code, unlessMap(() => sideCam.press(side)));
// a click or tap on a small thumbs up on a back window (src/kudos.js, Martin 2026-11-24): who gave it, and when,
// in a small label there for a few seconds; on the +N place the older ones. Only work at the click itself.
let kudoPop = null, kudoPopT = 0;
function showKudoWho(r) {
  if (!kudoPop) { kudoPop = document.createElement('div'); kudoPop.id = 'kudopop'; $('#hud').appendChild(kudoPop); }
  const at = (ms) => (ms ? new Date(ms).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false }) : '');
  const nm = (k) => escapeHtml((k[1] || mp?.nameOf(k[0]) || (k[0] === mp?.id ? mp.name : '') || 'A DRIVER').toUpperCase());
  const row = (k) => `<div><i style="--c:${kudosColour(k[0])}"></i>${nm(k)}${k[2] ? ` <small>${at(k[2])}</small>` : ''}</div>`;
  if (r.who) kudoPop.innerHTML = row(r.who);
  else {
    const list = r.older.slice(0, 4);
    kudoPop.innerHTML = list.map(row).join('') + (r.more > list.length ? `<div class="more">+${r.more - list.length} MORE</div>` : '');
  }
  kudoPop.style.transform = `translate(${Math.round(r.x)}px, ${Math.round(r.y)}px) translate(-50%, calc(-100% - 14px))`;
  kudoPop.classList.remove('out');
  clearTimeout(kudoPopT);
  kudoPopT = setTimeout(() => kudoPop.classList.add('out'), 3500);
}
// (and off the small thumbs, on a player's car: a thumbs up for them, or ours taken back, src/carlike.js)
const carLike = createCarLike({ mp: () => mp, camera, canvas: renderer.domElement, root: $('#hud'), touch: isTouch,
  can: () => mode === 'drive' && !overlayOpen() && !photos?.mix });
function canvasTap(x, y) {
  if (mode !== 'drive' || !kudos.pick) return;
  const rc = renderer.domElement.getBoundingClientRect();
  const r = kudos.pick(camera, x - rc.left, y - rc.top, rc.width, rc.height, isTouch ? 34 : 24);
  if (r && (r.who || r.older?.length)) { r.x += rc.left; r.y += rc.top; showKudoWho(r); return; }
  kudoPop?.classList.add('out');
  carLike.tap(x - rc.left, y - rc.top);
}
// (a finger: a short tap of its own, also while other fingers hold the pedals, where a phone makes no click;
// the click that may follow a lone tap is then not taken twice)
const taps = new Map();
let touchTapAt = -1e9;
renderer.domElement.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse') taps.set(e.pointerId, { x: e.clientX, y: e.clientY, t: e.timeStamp }); }, { passive: true });
renderer.domElement.addEventListener('pointerup', (e) => {
  const d = taps.get(e.pointerId);
  if (!d) return;
  taps.delete(e.pointerId);
  if (e.timeStamp - d.t > 600 || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 14) return;
  touchTapAt = performance.now();
  canvasTap(e.clientX, e.clientY);
}, { passive: true });
renderer.domElement.addEventListener('pointercancel', (e) => taps.delete(e.pointerId), { passive: true });
renderer.domElement.addEventListener('click', (e) => {
  if (performance.now() - touchTapAt < 800) return;
  canvasTap(e.clientX, e.clientY);
});
if (isTouch) touchTaps();      // (a phone's `click`s, also with the other thumb on a pedal: src/taps.js)
document.addEventListener('click', (e) => {
  const act = e.target.closest?.('[data-act]')?.dataset.act;
  if (!act) return;
  if (act === 'reset') goLastSpot();
  else if (act === 'home') homeHere();
  else if (act === 'track-toome') trackStart('toome');
  else if (act === 'track-drag') { if (mode === 'drive') goDrag(); }
  else if (act === 'track-raadi') trackStart('raadi');
  else if (act === 'track-velo') { if (mode === 'drive') goVelo(); }
  else if (act === 'track-drift') { e.target.closest('[data-act]').blur?.(); goDrift(); }
  else if (act === 'track-speed') { e.target.closest('[data-act]').blur?.(); goSpeed(); }
  else if (act === 'track-rx') { e.target.closest('[data-act]').blur?.(); goRx(); }
  else if (act === 'garage') openGarage();
  else if (act === 'city') switchCity(e.target.closest('[data-act]'));
  else if (act === 'land') landRow(e.target.closest('[data-act]'));
  else if (act === 'map') { if (!bigmap.isOpen) showOverlay('map'); }
  else if (act === 'cam') { e.target.closest('[data-act]').blur?.(); if (mode === 'drive') nextView(); }
  else if (act === 'options') toggleOptions();
  else if (act === 'laps') { e.target.closest('[data-act]').blur?.(); showOverlay('laps'); }   // (desktop's LAP TIMES button, Martin 1 Dec 2026)
  else if (act === 'full') toggleFull();
  else if (act === 'tyres') { e.target.closest('[data-act]').blur?.(); setTyres(tyres === 'gravel' ? 'road' : 'gravel'); }
  else if (act === 'fans') { e.target.closest('[data-act]').blur?.(); setFans(!fansOff); }
  else if (act === 'options-close') optEl.classList.add('hidden');
  else if (act === 'controls') { if (mode === 'drive') showOverlay('controls'); else setup.open(); }
});

// ---------------------------------------------------------------- no page zoom
// iOS Safari ignores user-scalable=no, so a stray second finger could pinch
// the whole page into a zoom there is no way out of. Block the gestures, and
// if the page ever does end up zoomed, snap it back.
for (const type of ['gesturestart', 'gesturechange', 'gestureend']) {
  document.addEventListener(type, (e) => e.preventDefault(), { passive: false });
}
// (one finger dragging the row of cars, the lap times board, the options panel, the race standings, the map's list of players or a drag race's list of whom to challenge is a scroll, and must be left alone)
document.addEventListener('touchmove', (e) => {
  if (e.touches.length === 1 && (phoneFull?.open || e.target.closest?.(SCROLLS))) return;      // (an iPhone's swipe for full screen too)
  if (e.cancelable) e.preventDefault();
}, { passive: false });
document.addEventListener('dblclick', (e) => e.preventDefault());
if (window.visualViewport) {
  const vp = document.querySelector('meta[name="viewport"]');
  const content = vp.content;
  let pending = 0;
  visualViewport.addEventListener('resize', () => {
    if (visualViewport.scale <= 1.01 || pending) return;
    pending = setTimeout(() => {
      pending = 0;
      vp.content = 'width=device-width, initial-scale=1, minimum-scale=1, maximum-scale=1';
      requestAnimationFrame(() => { vp.content = content; });
    }, 60);
  });
}
// Chrome on an iPhone sometimes lays the page out wider than it shows it, so the side at the notch is cut off
// and the page can be dragged sideways (Martin's and his son's iPhones, 22 to 25 Nov; ?vp=1 shows the sizes).
// In landscape it shows the page between the notch and the other edge, narrower than the screen (750 of 844).
// Two faults: the page laid out as wide as the whole screen, or laid out right but drawn larger (zoomed by
// 844/750, so the right side runs off: the garage on opening, 25 Nov). Either way the viewport is set to a
// different value and back, which makes the browser lay the page out and scale it anew, and the page is put
// back at its left edge whenever it has been dragged.
if (/iPhone|iPod/.test(navigator.userAgent)) {
  const vp = document.querySelector('meta[name="viewport"]');
  const content = vp.content;
  const notched = Math.max(screen.width, screen.height) / Math.min(screen.width, screen.height) > 2;
  const long = Math.max(screen.width, screen.height);
  let told = false, redo = 0, busy = false, total = 0;
  const off = () => {
    const vv = window.visualViewport;
    if (vv && (vv.scale > 1.01 || vv.width < innerWidth - 2)) return 'zoom';
    if (!content.includes('cover') && notched && innerWidth > innerHeight && innerWidth >= long - 1) return 'wide';
    return '';
  };
  // When setting the viewport anew does not help (Martin's iPhone 13 in Chrome, 1 Dec 2026: opened on its side,
  // GAS and the top buttons cut off on the right until the phone was turned upright and back), the whole page is
  // drawn smaller to fit the part that shows: laid out as wide as the browser says (so the sizes in vw still add
  // up), zoomed down to what shows, and everything fixed on the page laid out in that box (layout containment
  // makes the body their containing block). The browser shows the page from the notch's inset at the left, so the
  // box keeps its top left corner. Turned upright and back, the browser lays the page out right and it is let go.
  const INSET = { 812: 44, 896: 44, 844: 47, 926: 47, 852: 59, 932: 59, 874: 62, 956: 62 };
  let held = '';
  const hold = () => {
    const why = off(), vv = window.visualViewport;
    const sw = why === 'wide' ? long - 2 * (INSET[long] || 47) : why === 'zoom' && vv ? vv.width : 0;
    const sh = why === 'wide' ? innerHeight : why === 'zoom' && vv ? vv.height : 0;
    const z = sw > 200 && sh > 100 ? Math.round(sw / innerWidth * 1000) / 1000 : 1;
    const key = z < 0.995 ? `${z} ${innerWidth} ${Math.floor(sh / z)}` : '';
    if (key === held) return;
    held = key;
    const bs = document.body.style;
    if (key) Object.assign(bs, { right: 'auto', bottom: 'auto', width: `${innerWidth}px`, height: `${Math.floor(sh / z)}px`, zoom: z, contain: 'layout' });
    else Object.assign(bs, { right: '', bottom: '', width: '', height: '', zoom: '', contain: '' });
  };
  // (up and down the page stays where the swipe for full screen took it: src/iphonefull.js)
  const home = () => { const y = phoneFull?.tall ? scrollY : 0; if (scrollX || scrollY !== y) scrollTo(0, y); };
  const fit = () => {
    home();
    hold();
    if (busy || redo > 5 || total > 30 || !off()) return;   // (a browser it does not help is left alone)
    redo++; total++; busy = true;
    if (!told) { told = true; stats.trouble('vpWide'); }
    vp.content = 'width=device-width, initial-scale=1, minimum-scale=1, maximum-scale=1';
    requestAnimationFrame(() => requestAnimationFrame(() => { vp.content = content; home(); busy = false; hold(); }));
  };
  const soon = () => { redo = 0; for (const ms of [50, 300, 800, 1600, 3000]) setTimeout(fit, ms); };
  for (const ev of ['resize', 'orientationchange', 'pageshow', 'load']) addEventListener(ev, soon);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) soon(); });
  addEventListener('scroll', home, { passive: true });
  window.visualViewport?.addEventListener('resize', fit);
  window.visualViewport?.addEventListener('scroll', () => { if (visualViewport.scale <= 1.01 && (visualViewport.offsetLeft || scrollX)) scrollTo(0, phoneFull?.tall ? scrollY : 0); });
  soon();
  setInterval(() => { redo = Math.min(redo, 3); fit(); }, 2000);
}

// ---------------------------------------------------------------- frame loop
const FLY_IN = 1;                 // seconds from the drone to behind the car (from behind and over it, after the fade)
const OLD_FLY = params.get('flyin') === 'old';
const FADE_OUT = 0.3, FADE_IN = 0.5;   // seconds the drone's view goes dark, and the glide's first seconds come out of it
const PUSH_BACK = 9, PUSH_UP = 6;      // metres further back and higher than the chase camera the glide starts from
const flyM = new THREE.Matrix4();
let flyFade = null, flyFadeOn = -1;
// (the screen's colour over the view while it fades: the loading screen's deep violet, one element, its opacity only)
function setFlyFade(o) {
  if (Math.abs(o - flyFadeOn) < 0.01 && (o > 0) === (flyFadeOn > 0)) return;
  if (!flyFade) { flyFade = document.createElement('div'); flyFade.id = 'flyfade'; document.body.appendChild(flyFade); }
  flyFadeOn = o;
  flyFade.style.opacity = o.toFixed(3);
  flyFade.style.display = o > 0 ? 'block' : 'none';
}
const smooth = (t) => t * t * (3 - 2 * t);
const flyQ = new THREE.Quaternion();
const clock = new THREE.Timer();
const evenClock = params.get('evendt') === '0' ? null : createEvenClock();      // (the steps of the game's time in whole refreshes: src/evenclock.js)
let photos = null, treesHidden = false;
let shrinkTick = 0, tileTimer = 0, hudTimer = 0, elapsed = 0, mapTimer = 0;
const s0Short = () => CARS[carId].short.toUpperCase();
const idle = {};
const aloft = {};                  // our car as the things on the ground see it while it flies a kickflip
let rocketOff = false, flipOff = false, runThrust = false;   // the thrusters' buttons do nothing just now (waiting for a start); no kickflip (a race, a timed lap)
let flipWas = false, boostWas = false;   // FLIP / BOOST held last frame (a press where it does nothing says why, once a press)
// (Martin 27 Nov: "if a lap is ongoing, then quick small text pops up somewhere" when FLIP or X is pressed)
const flipWhy = (w = 'FLIP') => (rocketOff ? `NO ${w} BEFORE THE START` : raceMode?.ghost ? `NO ${w} IN A RACE`
  : stage?.running ? `NO ${w} ON STAGE` : (race?.running || velo?.running || speedLap?.running || ((RAPLA || HML || RIGA || RX_FAR) && rx?.running)) ? `NO ${w} ON A TIMED LAP`
  : driftRuns?.noFlip ? `NO ${w} ON A DRIFT RUN` : `NO ${w} ON THE TRACK`);

// Coming back from another tab: the first frames arrive late and unevenly while the browser warms
// up again. Don't count them as a struggling device, and ease the step size back in instead of
// letting the physics and camera jump between long and short steps.
clock.connect?.(document);
let settle = 0, dtSmooth = 1 / 60;
// ms the game has lost against the page's clock so far: a frame over 50 ms moves everything on by 50 only (below).
// Sent beside each position's stamp, so the server's race check reads the car's own speed, not the stall (worker/follow.js).
let lostMs = 0;
// Keep the screen on while the game is open (phones otherwise dim and lock it after a minute or so
// without a touch). The browser drops the lock whenever the page is hidden, so it is taken again on
// return; Safari only grants it after a tap, so the first touch or key asks too.
let wakeLock = null;
async function keepAwake() {
  if (wakeLock || document.hidden || !navigator.wakeLock) return;
  try {
    wakeLock = await navigator.wakeLock.request('screen');
    wakeLock.addEventListener('release', () => { wakeLock = null; });
  } catch { wakeLock = null; }
}
keepAwake();
for (const ev of ['pointerdown', 'touchend', 'keydown']) addEventListener(ev, keepAwake, { passive: true });
document.addEventListener('visibilitychange', () => {
  audio.setBackground?.(document.hidden || tabAside);   // no engine noise from a tab or app in the background (or one aside)
  if (document.hidden) { mp?.setDriving(!!raceMode?.holding); mp?.setWhere('away'); return; }   // (no frames run in a hidden tab to tell the server)
  keepAwake();
  clock.reset?.();
  settle = 1.5;
  // The first seconds back can be slow on the graphics card while it warms up again: after a short
  // settle that counts like any other slow spell (stepping down helps there, and the rung comes back
  // once the card has room again)
  gfx.hold(3);
  back = { at: performance.now(), n: 0, f: 0, js: 0, worst: 0, next: 2000 };
});

// what is driving the car: keyboard, gamepad, steering wheel or touch screen
const inpNow = () => (isTouch ? 'touch' : ctl === pads.state ? (pads.active?.prof.kind === 'wheel' ? 'wheel' : 'pad') : 'kb');
let capTold = false;             // the "held at 30 FPS" message has been shown
// (the charger going in or out changes what a battery saver allows: auto graphics judges afresh)
navigator.getBattery?.().then((bat) => bat.addEventListener('chargingchange', () => gfx.recheck())).catch(() => {});
let back = null;                 // the half minute after coming back to the tab: frame times logged, to see where a slow start goes
// Screens faster than 90 Hz (120, 144, 165 Hz laptops): only every 2nd (or 3rd) refresh is drawn, except
// on HIGH. Otherwise the graphics chip of such a laptop runs flat out even on LOW (Martin, 20 Nov: built-in
// Intel graphics near 100% on LOW). 120 Hz gives 60 frames a second, 144 Hz 72, 165 Hz 82, 240 Hz 80.
// (By the screen's own refresh, not by the calls that came: `perCall` in frame().)
let rafLast = 0, rafMs = 1000 / 60, rafDrawn = 0, paceWas = 0, paceBase = 1, paceK = 1;
// Which refreshes are drawn goes by the clock, not by counting them (Martin's Mac in fullscreen, 15 Dec 2026: the same
// build and settings smooth in one run and stuttering in the next, a picture shown twice in bursts of every other
// frame). Counted, one refresh the browser did not hand over put the next drawing a whole refresh late, a picture
// shown three refreshes; now a refresh comes in late, it is drawn: a drawing when half a refresh is left to its time.
// The garage and the menus at some 30 pictures a second on a computer (the night's ideas, Martin 17 Dec 2026: "menus 30
// fps"; `?menu30=0` every refresh): the drone over the town behind the garage needs no more, and the card and the fans
// rest. Only while nothing is queued, sent ahead or being made ready, so the start's work behind the garage goes at the
// full rate; the graphics level does not judge those frames (see gfx.hold below).
const MENU30 = !isTouch && params.get('menu30') !== '0';
// (a browser that holds the pictures at 30 a second to save the battery is told from a slow computer there: src/saver.js)
let saverTold = false;
const saver = MENU30 && params.get('saver') !== '0' ? createSaver({ told: (f) => { gfx.heldTo(f); if (f && !saverTold) { saverTold = true; stats.chip('sv'); } console.info(f ? `the browser hands out ${f} pictures a second at most (saving the battery?)` : 'the browser hands out the screen\'s own rate again'); } }) : null;
let menuSlow = false;
function menuEvery() {
  // (a phone's row of cars under the finger: the finger first, the town behind it stands still meanwhile and nothing of it is drawn)
  if (isTouch && mode === 'menu' && gmap?.rolls) { menuSlow = true; return Math.max(1, Math.round(66 / (steadyPace.known ? steadyPace.refresh : rafMs))); }
  menuSlow = MENU30 && mode === 'menu' && !quiet?.running && !readyOn && !readyWait && !intro?.fixed && jobs.pending === 0 && cardQueue.length === 0;
  return menuSlow ? saver?.asking ? 3 : Math.max(1, Math.round(33.3 / (steadyPace.known ? steadyPace.refresh : rafMs))) : 1;
}
// capMs: a frame rate cap the screen cannot give in whole refreshes (FRAME RATE 50 or 40 on a 60 Hz screen, src/pace.js):
// each picture is due capMs after the last one's due time, drawn at the refresh nearest it, so the rate is the cap's on
// average; a picture that came over a refresh late starts the count again from now
let capDue = 0;
function skipRefresh(ts, every, per, capMs = 0, screen = per) {
  if (every > 1 && ts - rafDrawn < per * (every - 0.5)) return true;
  if (capMs > 0) {
    if (ts < capDue - screen * 0.5) return true;
    capDue = ts - capDue > screen ? ts + capMs : capDue + capMs;
  } else capDue = 0;
  rafDrawn = ts;
  return false;
}
let crawl = 4;                              // frames in a row that took over 0.2 s (a crawl until the first quick frame: the start's own work is done at once)
// The drone's camera left standing (9, src/drone.js) and the car driven far from it: what is laid finely near the view stays with the camera, but a hand-made
// place the car comes to is built there too, or it would drive through its walls. One place a frame, all of them once each 120 m of the car's way (a lap's worn
// line lets go of what the camera is far from: asked all the time it would be built and thrown away again and again); the camera's word is the last.
let byCarAt = -1, byCarX = 1e9, byCarZ = 1e9, NEAR_VIEW = null;
function placesByCar(FD) {
  if ((FD.x - car.x) ** 2 + (FD.z - car.z) ** 2 < 200 * 200) return;
  if (byCarAt < 0) {
    if ((byCarX - car.x) ** 2 + (byCarZ - car.z) ** 2 < 120 * 120) return;
    byCarX = car.x; byCarZ = car.z; byCarAt = PLACES.length;
  }
  NEAR_VIEW ||= new Set([helTunnels, pave, roadWear, tartuParts, hmlParts, rigaParts, rigaOld, rigaTimber, rigaPetals, alive, nature, prnYards, prnGreens, hmlWalks, tartuKerbs, trackWoods, helRails, tapaRails, centreMarks, fuel, stores]);
  const P = PLACES[--byCarAt];
  if (!P || NEAR_VIEW.has(P)) return;
  pastel.on = !TARTU && P !== velodroom && P !== linnahallGate;
  jobs.place = true;
  try { warmer.scope(() => { P.update(car); P.update(FD); }); } finally { pastel.on = jobs.place = false; }
}
let PLACES = null, placeAt = 0;             // the places that build on approach, and which one is asked first
// For the freeze count in the stats (src/stats.js): when the game was last somewhere a long frame is not a
// freeze a player feels while driving (garage, GETTING READY, a jump or reset, the city map or options open,
// another window in front, the tab hidden). A long frame counts only if the whole of it came after that.
let quietAt = 0, frameTs = 0;
// what the last frame did, for the stats' account of a freeze (src/stats.js freeze()): the game's own code, its
// building and drawing parts (ms), new shader programs and new pictures on the graphics card, script memory
// (kpc: the browser builds shader programs on its own thread and says when they are done, see src/warm.js)
// (net: the other players' part; car: a step of another player's car went to the graphics card, see toCard)
const speedCut = createSpeedCut({ on: params.get('speedcut') !== '0' });
let speedCutAt = 0;
// The speed cut's steps applied, the small far things eased (Martin, 17 Dec 2026, of a recording of the Toomemägi lap:
// "a bit too sudden steps"): what is left out for being small on the screen far off goes a thing at a time as the share
// slides over some 0.8 s, not all of it in the frame the cut steps; the leafy trees' distance slides in scenery.js.
function speedCutStep(rawDt) {
  const c = speedCut.feed(camera.position, rawDt);
  if (c !== speedCutAt) { speedCutAt = c; setTreeSpeed(1 - TREE_CUT * c); terrain?.setCoarseFast(c >= COARSE_CUT); }
  const sm = SMALL_CUT * c, now = haze.small;
  if (now !== sm) haze.small = Math.abs(sm - now) < 2e-5 ? sm : now + (sm - now) * Math.min(1, rawDt / 0.4);
}
const lastFrame = { did: 0, js: 0, all: 0, build: 0, draw: 0, net: 0, car: 0, progs: 0, pnames: '', tex: 0, sized: 0, heap: 0, bwhat: '', kpc: !!renderer.extensions.has('KHR_parallel_shader_compile') };

for (const [t, ev] of [[window, 'blur'], [window, 'focus'], [document, 'visibilitychange']]) t.addEventListener(ev, () => { quietAt = performance.now(); });
const highPace = createHighPace();
let highWas = false;
// FRAME RATE in the options: FULL, a steady 40 or 30, or AUTO, which holds the frames to a steady rate once they keep
// missing the screen's (src/pace.js; Martin, 15 Dec 2026)
// (automated test runs, as for the detail: AUTO never steadies their frames, ?gfx=auto lets it)
// (a computer, an iPhone and an iPad have rules of their own there)
const steadyPace = createPace({ decide: !(navigator.webdriver && params.get('gfx') !== 'auto'), computer: SIXTY, easier: () => !!dynres?.helps, lighter: () => {
  const was = gfx.level;
  if (!gfx.lighter()) return false;
  console.info(`graphics: rung ${was} -> ${gfx.level} (for 40 a second, not 30)`);
  return true;
} });
// (AUTO's frame rate has changed, or another was picked: a computer's sharpness goes with it, see `paced` in src/dynres.js)
function paceStepped() {
  paceWas = steadyPace.extra;
  console.info(`frame rate: ${steadyPace.line(paceBase) || 'full'} (${steadyPace.why || 'picked'})`);
  if (SIXTY) dynresPut(dynres?.paced(steadyPace.why, paceWas > 0));
}
// The frame just drawn, told to all that goes by the frames' times: whether the card's timer can be believed, AUTO's steady
// rate, the sharpness steps, a tired phone. ms: its length; js: the game's own code in it; every, capMs: how long it was to
// stay (frame()); moved: the graphics level changed in it.
function ratesFrame(ms, js, every, capMs, driving, moved) {
  if (cardTrust.frame(ms, mode === 'drive' && !readyOn && !barOrGhost() && !document.hidden && !weighing())) timerWrong();
  const card = cardNow(), judged = !weighing() && driving && settle <= 0 && !bigmap?.isOpen && world.ready(car.x, car.z), per = steadyPace.known ? steadyPace.refresh : rafMs;
  steadyPace.frame(ms, js, card, judged, paceBase, moved);
  // (a cap by the clock, 40 or 50 on a 60 Hz screen: a frame's time is the cap's, and its longest gap a whole refresh more)
  const longest = capMs > 0 ? per * Math.ceil(capMs / per - 0.01) : per * every, budget = Math.max(per * every, capMs);
  // (late is half a refresh past that, and on a phone half the frame's time as it has been, which a picture a refresh late at
  // a steady 30 is not: its steady rate comes before its sharpness, src/dynres.js)
  dynresFrame(ms, js, card, budget, judged, longest + (SIXTY ? per : budget) / 2);
  if (wholeFrame && innerWidth * innerHeight * renderer.getPixelRatio() ** 2 > 1.7e6) wholeFrameOn(ms, js, card, budget, judged, longest + per / 2);
  if (cool) coolFrame(ms, longest, judged, moved);
  if (strain && dynres?.on && SIXTY && cardTrust.wrong) strainFrame(ms, judged);
  if (steadyPace.extra !== paceWas) paceStepped();
}
// the drag strip's photo finish (src/race/drag.js): draw() with our car and the other racer's put where the race's
// figures say they were as the first reached the line (poses.me, poses.them: a car's own place, or null: left out),
// every other car of the others hidden, all as before after
// Our own car drawn, whatever happened (Martin 2 Dec 2026, a phone on the drag strip: "Car disappeared on drag in
// mobile at some point", the speedo going on; not found in tests): its place and lean whole numbers, shown, in the
// scene, put right at once and told to /stats once a page with what was wrong
let carHid = false;
function ownCarDrawn() {
  const g = model.group, p = g.position, r = g.rotation;
  const why = !Number.isFinite(p.x + p.y + p.z) ? 'place' : !Number.isFinite(r.x + r.y + r.z) ? 'lean' : !g.visible ? 'hidden' : !g.parent ? 'out of the scene'
    : !(g.scale.x > 0 && g.scale.y > 0 && g.scale.z > 0) ? 'scale' : '';
  if (!why) return;
  if (!Number.isFinite(p.x + p.y + p.z)) p.set(car.x, car.y, car.z);
  if (!Number.isFinite(r.x + r.y + r.z)) { r.set(0, -car.yaw, 0); susK = 1; }
  g.visible = true; g.scale.set(1, 1, 1);
  if (!carHid) {
    carHid = true;
    stats.trouble('carhide'); console.warn('own car not drawn:', why);
    stats.error(`own car not drawn (${why}): ${carId}, drag ${drag?.phase || '-'}, watch ${watch?.active ? 1 : 0}, race ${raceMode?.ghost ? 1 : 0}, touch ${isTouch ? 1 : 0}`);
  }
}
function dragPhotoCars(poses, draw) {
  const g = model?.group, was = g && [g.position.clone(), g.rotation.clone(), g.visible];
  if (g && poses) {
    const q = poses.me;
    if (!q) g.visible = false;
    else {
      const fx = Math.sin(q.yaw), fz = -Math.cos(q.yaw), off = car.a - car.spec.wheelbase / 2;
      g.position.set(q.x + fx * off, world.heightAt(q.x, q.z), q.z + fz * off); g.rotation.set(0, -q.yaw, 0); g.visible = true;
    }
  }
  const id = drag?.duelId, put = poses && id ? new Map([[id, poses.them && { ...poses.them, y: world.heightAt(poses.them.x, poses.them.z) }]]) : null;
  try { return mp ? mp.only(new Set(id ? [id] : []), draw, put) : draw(); } finally {
    if (was) { g.position.copy(was[0]); g.rotation.copy(was[1]); g.visible = was[2]; }
  }
}
// The chase camera and its other views while driving (moved out of frame, which is near V8's 60 KB limit for its best
// compiler: tools/fast-code.cjs). tg: the car it follows; WV: the watched car, if any.
function driveCam(tg, speed, dt, rawDt, WV) {
  // Everything here eases a few rig numbers (heading, distance, height, slope) and then places the
  // camera exactly from them. Easing the camera's position instead leaves it trailing the car by a
  // length that depends on the frame time, so at speed every uneven frame nudged the view back or forth.
  const ease = (rate) => 1 - Math.exp(-rate * dt);
  let d = tg.yaw - camYaw;
  d = Math.atan2(Math.sin(d), Math.cos(d));
  // (a car being thrown over by a wall, cars/crash.js: the view holds its heading, and comes round behind the car
  // once it stands again; landed end over end it faces back the way it came)
  if (!tg.crash) camYaw += d * ease(3 + speed * 0.08);
  const cx = Math.sin(camYaw), cz = -Math.cos(camYaw);
  // a street photo is narrower than the game's view, so over photos the camera backs off and zooms in
  const pm = photos?.mix ?? 0;
  // (a bus sets its own rig: further back and higher, so its 12 metres fit the view)
  const cs = tg.spec.cam || {};
  // under a ceiling (a tunnel's, world.ceilAt: the Pirita velodrome's underpass, Martin 1 Dec "adjust camera angles in
  // there so you are able to see in it") the rig comes in closer and down to under it, from a little before the car
  // goes in until a little after it is out
  const roofOver = (x, z) => world.ceilAt(x, z, tg.y + 0.3);
  const roofNear = Math.min(roofOver(tg.x, tg.z), roofOver(tg.x + Math.sin(tg.yaw) * 7, tg.z - Math.cos(tg.yaw) * 7), roofOver(tg.x - cx * 4, tg.z - cz * 4)) < Infinity ? 1 : 0;
  camRoof = camSnap ? roofNear : camRoof + (roofNear - camRoof) * ease(3);
  // (CLOSE: 0.715 of the distance (0.68 for an hour: "move the close chase just a bit back again, somewhere in the middle"), half as much more of it with speed, and the eye a seventh lower, eased over half a second
  // either way; a quarter lower and 0.75 at first, Martin: "move it a bit higher", then "just a touch closer. Do not reduce
  // the height. Also reduce the amount of how much the distance grows out when speed grows")
  const wantClose = camView === 'close' || (!!WV && (camView === 'bonnet' || camView === 'bumper')) ? 1 : 0;
  closeMix = camSnap ? wantClose : closeMix + (wantClose - closeMix) * ease(5);
  const near = smooth(closeMix);
  // (the regular chase 10 cm further back and a fifth more pull-back with speed, Martin 15 Dec: "move it 10cm more back
  // and allow it to go more out when speed increases. allow 20% more than now"; CLOSE kept as it was)
  // (CLOSE a touch further back and higher, and more pull-back with speed, Martin 16 Dec: "the nearer chase cam, lets bring
  // it just a touch higher and more far away. also increase the distance a bit when speed is growing": 0.715 to 0.75 of
  // the distance, the speed's share 0.5 to 0.7 of the chase's, the eye a tenth lower where it was a seventh)
  // (the distance itself, a phone's too: src/cars/viewdist.js. rearShift: what gives every car the same gap behind its own back end)
  const wantDist = viewDist(speed, near, isTouch, cs.dist ?? 0) * (1 + 0.45 * pm) * (1 - 0.3 * world.ceilClose() * camRoof) + rearShift(tg.spec);
  const top = tg.y + (tg.inWater ? Math.min(3, tg.waterTime) : 0);
  // how steeply the ground falls away ahead (positive downhill), read off the ground itself
  if (!tg.airborne && !tg.inWater) {
    const gy = tg.y + 0.4;
    const fall = (world.groundAt(tg.x - cx * 4, tg.z - cz * 4, gy) - world.groundAt(tg.x + cx * 4, tg.z + cz * 4, gy)) / 8;
    camSlope += (Math.max(-0.3, Math.min(0.3, fall)) - camSlope) * ease(2.5);
  }
  const camSnap0 = camSnap;
  if (camSnap) { camSnap = false; camDist = wantDist; camY = top; camSlope = 0; }
  else {
    camDist += (wantDist - camDist) * ease(5);
    // (a car falling or rising fast, off the TV tower's terrace say: the height eased alone trails it by its speed
    // over 10, five metres at 180 km/h down, and the car left the view at the bottom, Martin 30 Nov. From 6 m/s up
    // or down the rig is carried along with the car, all of its move from 12 m/s, and eases only the rest; bumps
    // and kerbs are far slower than that and keep their easing)
    const dy = top - camTop0, vy = Math.abs(dy) / Math.max(dt, 1e-3);
    if (vy > 6 && Math.abs(dy) < 6) camY += dy * Math.min(1, (vy - 6) / 6);
    camY += (top - camY) * ease(10);
    if (Math.abs(top - camY) > 6) camY = top;
  }
  camTop0 = top;
  // downhill the rig tips forward with the slope and a little past it, so the car does not hide the road
  const down = Math.max(0, camSlope);
  const eye = (2.35 + (cs.up ?? 0)) * (1 - 0.1 * near), eyeLook = (1.15 + (cs.look ?? 0)) * (1 - 0.12 * near);
  camPos.set(tg.x - cx * camDist, camY + eye + (1.9 - eye) * camRoof + camDist * down * 1.35 * (1 - camRoof), tg.z - cz * camDist);
  // (kept over the ground under it; in a tunnel not lifted by the deck beside it, and kept under the ceiling)
  const eyeIn = world.at === undefined ? world : world.at(camPos.x, tg.y + 1, camPos.z);        // (a Helsinki tunnel has a floor of its own under the hill)
  const floor = eyeIn.heightAt(camPos.x, camPos.z) + 0.9, ceil = camRoof > 0 || eyeIn !== world ? roofOver(camPos.x, camPos.z) : Infinity;
  if (camPos.y < floor && !(camRoof > 0.3 && floor > tg.y + 1.8)) camPos.y = floor;
  if (camPos.y > ceil - 0.35) camPos.y = Math.max(ceil - 0.35, tg.y + 0.8);
  // (in there it looks further along, over the roof, down the tunnel)
  const ahead = 2 + 6 * camRoof;
  camLook.set(tg.x + cx * ahead, camY + eyeLook + (1.05 - eyeLook) * camRoof - down * 3 * (1 - camRoof), tg.z + cz * ahead);
  // above 150 km/h the view stretches a touch more and the edges close in a little
  const fast = Math.min(1, Math.max(0, (speed - 41.7) / 33));
  let warp = fast * fast * (3 - 2 * fast);
  let wantFov = (58 + Math.min(speed, 60) * 0.22 + warp * 4) * (1 - 0.3 * pm);
  const fx = Math.sin(tg.yaw), fz = -Math.cos(tg.yaw);
  if (ctl.look && !board?.open) {
    // B held: look back from just in front of the car's nose, over the roof down the road behind. The rig
    // swings on the chase camera's eased heading (camYaw), so in a turn it drags behind the car a little
    // instead of being bolted to it.
    const half = tg.halfLen;
    camPos.set(tg.x + cx * (half + 6.5), tg.y + 2.7 + (cs.up ?? 0) * 0.5, tg.z + cz * (half + 6.5));
    camPos.y = Math.max(camPos.y, (world.at === undefined ? world : world.at(camPos.x, tg.y + 1, camPos.z)).heightAt(camPos.x, camPos.z) + 0.9);
    camLook.set(tg.x - cx * 18, tg.y + 0.9, tg.z - cz * 18);
    wantFov = 62; warp = 0; camSwoop = 0;
  } else {
    droneMix = Math.max(0, Math.min(1, droneMix + (camView === 'drone' ? dt : -dt) / VIEW_BLEND));
  }
  const dw = ctl.look && !board?.open ? 0 : smooth(droneMix);
  if (dw > 0) {
    // A drone following the car from above, set back so the road coming up shows. It turns with the
    // direction the car is travelling, averaged over a few seconds: a donut or a quick swerve averages
    // out to almost nothing and barely moves it, and once the car settles on a new heading it swings
    // round smoothly.
    if (speed > 1) {
      // (backing up, the way the car faces counts, so reversing out of a spot does not turn the view round)
      const sg = tg.vx < -0.5 ? -1 : 1;
      const tx = sg * (Math.sin(tg.yaw) * tg.vx + Math.cos(tg.yaw) * tg.vy), tz = sg * (-Math.cos(tg.yaw) * tg.vx + Math.sin(tg.yaw) * tg.vy);
      const k = 1 - Math.exp(-dt / 2.2);
      droneDir.x += (tx / speed * Math.min(1, speed / 4) - droneDir.x) * k;
      droneDir.y += (tz / speed * Math.min(1, speed / 4) - droneDir.y) * k;
    }
    const sure = Math.min(1, Math.hypot(droneDir.x, droneDir.y));
    if (sure > 0.05) {
      let dd = Math.atan2(droneDir.x, -droneDir.y) - droneYaw;
      dd = Math.atan2(Math.sin(dd), Math.cos(dd));
      droneYaw += dd * (1 - Math.exp(-dt * 1.4 * sure * sure));
    }
    const dx = Math.sin(droneYaw), dz = -Math.cos(droneYaw);
    const h = 30 + Math.min(speed, 60) * 0.3, ahead = 12 + Math.min(speed, 60) * 0.5;
    camPos.lerp(dronePos.set(tg.x - dx * h * 0.55, camY + h, tg.z - dz * h * 0.55), dw);
    camLook.lerp(droneLook.set(tg.x + dx * ahead, camY, tg.z + dz * ahead), dw);
    wantFov += (55 - wantFov) * dw; warp *= 1 - dw;
  }
  // BONNET and BUMPER: bolted to the body as it is drawn (its lean on the springs too), no easing in or out: a cut, as
  // a broadcast's onboard. Our own car only: watching somebody, those two are CLOSE (their model's shape is not ours to read)
  eyeOn = false;
  if ((camView === 'bonnet' || camView === 'bumper') && !WV && !(ctl.look && !board?.open) && model) {
    eyeOn = carCams.pose(camView, model, elapsed, camPos, camLook);
    if (eyeOn) { wantFov = (camView === 'bonnet' ? 64 : 68) + warp * 4; camSwoop = 0; }
  }
  // Waiting on the drag strip's line (Martin 27 Nov 2026: "raise the camera and tilt it around a bit, so you can see if
  // someone has arrived. always try to show at least half of the other car's place too. cam lock to usual driving
  // screen once it is starting"): the view rises behind the two lanes and swings slowly from side to side round a
  // point between our car and the other lane's spot, so both stay in the picture; when the tree starts it is the
  // chase view again within about half a second (a race of two: once its hold is over, Martin 28 Nov, see HOLD_S in
  // src/race/drag.js).
  const wvw = drag?.waitView, wOn = !!wvw && !(ctl.look && !board?.open) && !WV;
  if (wvw) { dragWait.x = wvw.x; dragWait.z = wvw.z; dragWait.ox = wvw.ox; dragWait.oz = wvw.oz; dragWait.yaw = wvw.yaw; }
  // (eased by the wall clock: on a slow computer the game's own runs slower, and the view must be down by green)
  dragWait.k += ((wOn ? 1 : 0) - dragWait.k) * (1 - Math.exp(-(wOn ? 0.8 : 6) * Math.min(rawDt, 0.25)));
  if (!wOn && dragWait.k < 0.002) { dragWait.k = 0; dragWait.t = 0; }
  if (dragWait.k > 0) {
    const W = dragWait;
    if (wOn) W.t += dt;
    // (straight behind at first, then about 30 degrees to either side and back over some 18 s, the height
    // breathing a little, round the point midway between the two lanes; looking down past it, so both spots sit
    // a little above the middle of the picture, clear of the map and the question at the bottom)
    const mx = (W.x + W.ox) / 2, mz = (W.z + W.oz) / 2, gy = world.heightAt(mx, mz);
    const a = W.yaw + Math.sin(W.t * 0.35) * 0.5, ax = Math.sin(a), az = -Math.cos(a);
    // (6.6 m up, was 5.6: above the start arch's beam since it came down to 4.3 m clear, 2 Dec; the cars seen under it)
    dragWaitPos.set(mx - ax * 12.5, gy + 6.6 + Math.sin(W.t * 0.23) * 0.5, mz - az * 12.5);
    dragWaitLook.set(mx + ax, gy - 1.2, mz + az);
    const k = smooth(W.k);
    camPos.lerp(dragWaitPos, k); camLook.lerp(dragWaitLook, k);
  }
  // On the TV tower's lift (Martin 29 Nov: "when going with the lift, bring the camera back and higher and turn around
  // slowly showing the panorama views"): the view stands 16 m back and 8 m up and goes round the car at about a
  // turn a minute, looking out past it; eased in over a second or so, back to the chase view as the car is let go.
  const lOn = !!tower?.lift.carried() && !(ctl.look && !board?.open) && !WV;
  // (from a little to one side of the tower, turning away from it, so the most of the ride looks out over the city)
  if (lOn && liftCam.k === 0) { liftCam.a = tower.lift.towerYaw(tg.x, tg.z) + 0.9; liftCam.t = 0; liftCam.w = 0; liftCam.dir = 1; }
  liftCam.k += ((lOn ? 1 : 0) - liftCam.k) * (1 - Math.exp(-(lOn ? 0.9 : 2) * Math.min(rawDt, 0.25)));
  if (!lOn && liftCam.k < 0.002) liftCam.k = 0;
  if (liftCam.k > 0) {
    if (lOn) {
      // (Martin 30 Nov: "make left button rotate the camera left and right to the right": steering turns the view
      // round at up to about 50 degrees a second; let go, it drifts on slowly the way it was last turned)
      const st = board?.open || setup.isOpen ? 0 : (ctl.right || 0) - (ctl.left || 0);
      if (Math.abs(st) > 0.05) liftCam.dir = Math.sign(st);
      const want = Math.abs(st) > 0.05 ? st * 0.9 : liftCam.dir * 0.11 * Math.min(1, liftCam.t / 3);
      liftCam.w += (want - liftCam.w) * (1 - Math.exp(-5 * Math.min(rawDt, 0.25)));
      liftCam.t += dt; liftCam.a += dt * liftCam.w;
    }
    const a = liftCam.a, ax = Math.sin(a), az = -Math.cos(a);
    liftPos.set(tg.x - ax * 16, tg.y + 8, tg.z - az * 16);
    tower.lift.clear(liftPos);
    liftPos.y = Math.max(liftPos.y, world.heightAt(liftPos.x, liftPos.z) + 2);
    liftLook.set(tg.x + ax * 10, tg.y - 0.5, tg.z + az * 10);
    const k = smooth(liftCam.k);
    camPos.lerp(liftPos, k); camLook.lerp(liftLook, k);
    wantFov += (64 - wantFov) * k;
  }
  if (skywheel) wantFov = skywheel.view(tg, camPos, camLook, wantFov, rawDt, board?.open || setup.isOpen ? 0 : (ctl.right || 0) - (ctl.left || 0), (ctl.look && !board?.open) || !!WV, smooth);
  if (raketti) wantFov = raketti.view(camPos, camLook, tg, wantFov, Math.min(rawDt, 0.25), mode === 'drive' && !(ctl.look && !board?.open) && !WV);      // (up Linnanmäki's tower: src/world/hel/raketti.js)
  // 5 / 6: round to the car's side from whichever of those it is (B held looks back as ever)
  if (camSnap0) sideCam.snap();
  const sv = sideCam.update(tg, camYaw, dt, camera.aspect, camPos, camLook, !(ctl.look && !board?.open));
  if (sv.w > 0) { wantFov += (sv.fov - wantFov) * sv.w; warp *= 1 - sv.w; }
  tunnel += (warp - tunnel) * Math.min(1, dt * 2);
  if (flyIn && flyIn.dark > 0) {
    // (the drone's view goes dark where it stands; then the glide starts behind and over the car, out of the dark)
    flyIn.dark -= dt;
    camera.position.copy(flyIn.from);
    camera.fov = flyIn.fov;
    if (flyIn.dark <= 0) {
      flyIn.from.set(camPos.x - camLook.x, 0, camPos.z - camLook.z).normalize().multiplyScalar(PUSH_BACK).add(camPos);
      flyIn.from.y = camPos.y + PUSH_UP;
      flyIn.q0.setFromRotationMatrix(flyM.lookAt(flyIn.from, camLook, camera.up));
      flyIn.fov = wantFov;
      flyIn.lit = true;
      camera.position.copy(flyIn.from);
      setFlyFade(1);
    } else setFlyFade(1 - flyIn.dark / FADE_OUT);
  } else if (flyIn) {
    flyIn.t = Math.min(1, flyIn.t + dt / FLY_IN);
    if (flyIn.lit) setFlyFade(Math.max(0, 1 - (flyIn.t * FLY_IN) / FADE_IN));
    const k = smooth(flyIn.t), ky = smooth(Math.max(0, (flyIn.t - 0.12) / 0.88));   // stay up a moment, then drop in
    camera.position.set(
      flyIn.from.x + (camPos.x - flyIn.from.x) * k,
      flyIn.from.y + (camPos.y - flyIn.from.y) * ky,
      flyIn.from.z + (camPos.z - flyIn.from.z) * k);
    camera.fov = flyIn.fov + (wantFov - flyIn.fov) * k;
  } else if (camSwoop > 0) { camSwoop -= dt; camera.position.lerp(camPos, ease(8)); }
  else camera.position.copy(camPos);
  if (!flyIn && flyFadeOn > 0) setFlyFade(0);
  if (!flyIn) camera.fov += (wantFov - camera.fov) * Math.min(1, dt * 3);
}
// The points the car will be at in the next 8 s (Hämeenlinna; ChatGPT's plan of 21 Dec 2026, #2274): every 80 m along its
// heading out to its speed's 8 s (120 to 400 m), for the order the map's squares load in (world.update's `ahead`). Made
// once, written in place.
const AHEAD = { n: 0, xz: new Float64Array(10) };
function loadAhead() {
  const v = Math.abs(car.vx || 0), reach = Math.min(400, Math.max(120, v * 8)), sx = Math.sin(car.yaw) * Math.sign(car.vx || 1), sz = -Math.cos(car.yaw) * Math.sign(car.vx || 1);
  AHEAD.n = v < 3 ? 0 : Math.min(5, Math.ceil(reach / 80));
  for (let i = 0; i < AHEAD.n; i++) { const d = Math.min(reach, 80 * (i + 1)); AHEAD.xz[2 * i] = car.x + sx * d; AHEAD.xz[2 * i + 1] = car.z + sz * d; }
  return AHEAD;
}

// A frame's building. It comes after the picture (Martin, 24 Dec 2026, of office laptops: "smooth playin gis nr 1 priority"; phones since 26 Dec,
// an iPhone 13 reported choppy; how and why in src/buildroom.js; `?buildlast=0` before it, as it was): a picture is never held back by it, and
// it takes what the frame has left.
const BUILD_LAST = params.get('buildlast') !== '0';
// (builtMs: what the building after the last picture took; owed: the part of it that ran past the next refresh, told with the frame after: createOwed)
let built = true, buildHere = false, frameFrom = 0, frameJs = 0, builtMs = 0;
const owed = createOwed();
// (ms of this frame left until the next picture is asked for)
function buildLeft() { return frameFrom + pace - buildKeep(pace) - performance.now(); }
// (and for a second drawing of the scene, the car's mirror or the water's: while somebody drives they wait for a frame that has room for one; `?mirrorroom=0` not)
const MIRROR_ROOM = BUILD_LAST && params.get('mirrorroom') !== '0';
function mirrorRoom() { return MIRROR_ROOM && jobs.live ? buildLeft() : Infinity; }
const buildAfter = BUILD_LAST ? createAfter(() => {
  if (built) return;
  built = true;
  const from = performance.now();
  buildStep();
  builtMs = lastFrame.build;
  owed.done(from, performance.now(), lastFrame);
  lastFrame.js = frameJs + lastFrame.build;
  lastFrame.all = frameJs + builtMs;
  // (what it sent to the card is taken in now, while the card waits, not with the next frame's drawing)
  if (sentNow || carSent || jobs.sentPx) renderer.getContext().flush();
}) : null;
function buildStep() {
  // queued building work (map squares, painted fronts, ground tiles): a few milliseconds of it every frame
  // (the queue gets about a third of a frame: 5 ms at 60 a second, more where frames are longer, so that the
  // work gets done as fast by the clock on a slow machine)
  // Work that has waited over 4 s (an old computer, or a very fast drive into the centre) is hurried: up
  // to half a frame of it, no rests, and bigger steps into the picture. An empty street is worse than a
  // slower frame. What counts as a long step is a share of the frame time too (12 ms at 60 a second).
  const q0 = performance.now();
  sentNow = carSent = 0;
  // (and while GETTING READY waits for it: the car is held at a start, nobody is watching the road go by)
  const frameMs = pace, hurry = jobs.live && (jobs.waited > 4000 || warmer.waited > 4000 || (readyOn > 0 && readyAll) || barOrGhost());
  // (and after the picture there is only as much of it as the frame has left: src/buildroom.js)
  const share = Math.max(2.5, Math.min(14, frameMs * 0.3)), some = BUILD_LAST ? buildRoom(share, buildLeft(), jobs.waited) : share;
  warmer.scope(() => jobs.tick(hurry ? Math.max(5, Math.min(50, frameMs * 0.5)) : some, Math.max(12, frameMs * 0.25), hurry, BUILD_LAST && !hurry));
  const qJobs = performance.now() - q0;
  // what all that added to the scene: made ready unseen, then let in (src/warm.js). Not in a frame where the
  // queue's step was a long one, and after a long step of its own the queue rests: one long thing a frame.
  // (another player's car, a step of it: see toCard. Not on top of a picture the queue sent or a long step of
  // it, but not kept waiting for more than a third of a second either)
  // (a page's start on a computer: what stands in the scene unseen takes that way to the card too, once the garage's
  // scene has stood for a third of a second with nothing loading or queued, or at DRIVE if that comes first: cardAhead)
  if (!startAhead && world.ready(car.x, car.z)) {
    aheadCalm = jobs.pending === 0 && world.pending() === 0 && !(terrain?.pending() > 0) ? aheadCalm + 1 : 0;
    if (aheadCalm > 20 || mode === 'drive') cardAhead();
  }
  if (cardQueue.length && ((!jobs.sentPx && performance.now() - q0 < 6) || ++cardWait > 20)) { cardWait = 0; const px = cardStep(); if (px) { jobs.tell(px); carSent = lastFrame.car = 1; } }
  const q1 = performance.now();
  let qWarm = 0;
  // (a phone's warmer keeps small steps while somebody drives: Martin, 18 Dec 2026, his phone down Baeri to the Orident
  // house after a start, "a bit hitchy", the three longest hitches 216, 208 and 192 ms "building (warmer)". Its steps grow
  // with the frame's length, so that the work keeps its pace by the clock, and four times again when work has waited 4 s:
  // a test drive as a phone with its processor slowed four times had steps 12 frames' worth, a stage of 51 things
  // compiled and 36 pictures, 1.7 megapixels, sent in one frame of 79 ms of the warmer alone, which made the next frame
  // long and its step bigger again. While somebody drives a phone's step is two frames' worth at 60 a second at most,
  // hurried or not, and a hurried one comes every other frame whatever the queue took, so nothing waits on it for long;
  // under GETTING READY or the DRIVE bar, where nobody watches the road, as before)
  const covered = !jobs.live || readyOn > 0 || barOrGhost(), phoneStep = isTouch && !covered, wHurry = hurry && !phoneStep;
  // (after the picture, with nothing left of the frame: every third frame only)
  const spent = BUILD_LAST && !covered && buildLeft() < 1 && warmerOut < 2;
  if (!jobs.live || wHurry || (q1 - q0 < Math.max(8, frameMs * 0.15) && !spent) || (phoneStep && hurry && warmerOut > 0)) {
    warmerOut = 0;
    const wk = (frameMs / 16.7) * (wHurry ? 4 : 1);
    warmer.tick(phoneStep ? Math.min(2, wk) : wk);
    qWarm = performance.now() - q1;
    if (jobs.live && !wHurry && performance.now() - q1 > Math.max(8, frameMs * 0.15)) jobs.rest();
  } else warmerOut++;
  // (what was built while nobody drove gets its programs now, while the road is not watched: see readyUnseen in src/warm.js)
  if (mode === 'drive') { if (covered) warmer.readyUnseen(); sizesAhead(covered); }
  // Phones: pictures of things that are in the scene but have not been drawn yet go to the graphics card ahead
  // (world/phonetex.js `ahead`), about a 512 px picture's worth a frame, in a frame that sent no other picture and
  // had little else to do; faster while nobody watches the road (GETTING READY). Behind the menu only the resting.
  if (shrinker && !sentNow && !jobs.sentPx && !carSent && performance.now() - q0 < 6 && shrinker.ahead(mode === 'drive' ? 2.6e5 * Math.min(4, frameMs / 16.7) * (jobs.live && !readyOn ? 1 : 4) : 0) > 0) sentNow++;      // (counted: the mirror waits a frame, see reflect.frame below)
  lastFrame.build = performance.now() - q0;
  // (which part of that was the longest, for a hitch named "building": the queue's longest step by its label, a car
  // on its way to the card, the warmer, a phone's pictures sent ahead; see src/hitches.js `what`)
  { const qCard = q1 - q0 - qJobs, qRest = lastFrame.build - qJobs - qCard - qWarm, m = Math.max(qJobs, qCard, qWarm, qRest);
    lastFrame.bwhat = m === qJobs ? jobs.top : m === qCard ? 'a car to the card' : m === qWarm ? (warmer.did ? `warmer: ${warmer.did}` : 'warmer') : 'pictures ahead'; }
  part.build += (lastFrame.build - part.build) * 0.05;
}

// (first drawings of new kinds of things, by stand-ins in this frame's drawing: some at once behind a bar, on the road one, in a frame that sends
// nothing else to the card; ten frames' wait at most. src/firstdraw.js)
let firstWait = 0;
function firstDrawings() {
  if (!firstDraws.left && !firstDraws.unbuilt) return;
  if (careful?.on) return;                          // (a phone whose new things are drawn and noted one by one)
  const road = mode === 'drive' && !readyOn && !barOrGhost();
  if (road && (sentNow || carSent || jobs.sentPx) && ++firstWait < 10) return;
  firstWait = 0;
  firstDraws.put(road ? 1 : isTouch ? 4 : settling ? 12 : 4);
}

function frame(ts) {
  requestAnimationFrame(frame);
  if (tabAside) return;                       // (another tab plays: nothing drawn or worked out here, see standAside)
  const gap = ts - rafLast;
  saver?.tick(gap, menuSlow, rafDrawn === rafLast);
  rafLast = ts;
  if (gap > 2 && gap < 50) rafMs += (gap - rafMs) * 0.05;
  steadyPace.tick(gap);
  // (HIGH: every refresh of a fast screen while the device holds it, else as the others: src/highpace.js)
  if (gfx.mode !== 'high') highWas = false; else if (!highWas) { highWas = true; highPace.reset(); }
  const steadyNow = mode === 'drive' && !readyOn && !barOrGhost() && !document.hidden && ts - Math.max(driveT, openT, placedAt) > 15000;
  // (a computer goes by the screen's own refresh, not the calls' mean: a card that cannot keep up misses calls, the mean
  // grew and a 120 Hz screen passed for one of 60, whose pictures of 17 and 25 ms in turn nothing took for uneven, 24 Dec 2026)
  // (phones too since 26 Dec 2026: an Android phone's mean went to and fro over the line between a screen of 60 and one of 120, and its pictures between 30 and 40 a second with it)
  const perCall = steadyPace.known ? steadyPace.refresh : rafMs;
  const baseEvery = gfx.mode === 'high' ? highPace.feed(gap, ts, steadyNow, gfx.meter.js)
    : Math.max(1, Math.ceil((1000 / perCall - 5) / 90));
  // (a steady rate, src/pace.js: the refreshes each picture stays, counted from the screen's own refresh, not from the
  // calls' mean, which a device that misses refreshes makes longer)
  const every = Math.max(steadyPace.every(baseEvery), menuEvery());
  paceBase = baseEvery;
  const capMs = menuSlow ? 0 : steadyPace.gapMs(baseEvery);
  paceK = steadyPace.known ? Math.max(every, capMs / steadyPace.refresh) / baseEvery : 1;
  if (skipRefresh(ts, every, every > baseEvery && steadyPace.known ? steadyPace.refresh : gfx.mode === 'high' ? highPace.refresh : perCall,
    capMs, steadyPace.known ? steadyPace.refresh : rafMs)) return;
  const t0 = performance.now();
  frameFrom = Math.min(ts, t0);
  if (readyOn) getReadyStep(t0);
  lag.poll();
  clock.update(ts);
  const rawDt = clock.getDelta(), evenDt = evenClock ? evenClock.step(rawDt, steadyPace.known ? steadyPace.refresh / 1000 : 0) : rawDt;
  // (no time gone by: three's Timer gives 0 for a frame run while the page is hidden, and a step of 0 s broke the car
  // into NaN, the speedo reading NaN and the car gone, 2 Dec 2026; such a frame has nothing to move or draw)
  if (!(rawDt > 0)) return;
  if (BUILD_LAST) owed.asked(ts, lastFrame);
  const gapJs = lastFrame.js;                 // (the page's work in the time since the last picture)
  const gapFrom = frameTs;
  frameTs = ts;
  let dt = Math.min(evenDt, 0.05);
  if (settle > 0) {
    settle -= dt;
    dtSmooth += (Math.min(dt, 1 / 30) - dtSmooth) * 0.15;
    dt = dtSmooth;
  } else dtSmooth = dt;
  lostMs += Math.max(0, evenDt - dt) * 1000;
  elapsed += dt;
  // controllers: read every frame; one that was touched last (or chosen in the options) drives
  ctl = pads.poll(mode === 'drive' && !setup.isOpen) ? pads.state : input.state;
  if (drone?.flying) ctl = drone.drives(ctl, ctl === pads.state, car);
  setup.update();
  padMenu();
  if (!car) return;
  // (a frame that ends a quiet spell, or starts one, is not a felt freeze either)
  if (mode !== 'drive' || readyOn || barOrGhost() || dropping || respawning || overlayOpen() || document.hidden || !document.hasFocus() || !world.ready(car.x, car.z)) quietAt = performance.now();
  // building work is spread over frames only while somebody drives and watches the road (src/jobs.js).
  // Not at a crawl either (under 5 frames a second for a while: drawing without a graphics card, a test taking
  // pictures): there a frame is too long to hide anything in, and the queue would take minutes.
  crawl = rawDt > 0.2 ? Math.min(crawl + 1, 8) : 0;
  // (a freeze stands out from smooth driving: on a device crawling along at under 5 frames a second
  // every frame is slow, which the frame rate in the stats already shows)
  const felt = gapFrom > quietAt && crawl < 4;
  // spectating (src/spectate.js): WV the watched car once the camera is on it, WF where the world
  // streams in (the watched car, even before that); our own car waits, stopped
  // (FD: the drone's stand-in while it flies, a car's fields at the ground under it: what goes along with the view goes with that)
  const FD = drone?.body || null, WV = watch?.view || null, WF = watch?.focus || FD || car;
  jobs.setLive(mode === 'drive' && !dropping && !document.hidden && crawl < 4 && world.ready(WF.x, WF.z));

  // hold the car still while the ground under it is still loading (after a jump across the map)
  // (and while the city map is open)
  if (world.ready(car.x, car.z) && !bigmap.isOpen) {
    // (on the race grid a four-wheel-drive car waits with the clutch in, revving: src/cars/physics.js)
    car.gridHold = !!(raceMode?.pin || stage?.pin);
    // (a car with thrusters: in a race, on a timed lap and on the Raadi stage neither FLIP nor BOOST works (Martin
    // 27 Nov, "lets remove boost option from timed efforts": the server then judges its laps by its motors alone),
    // nor while the car waits for its start, where the tank is filled)
    if (car.rocket) {
      ctl.rocketOff = rocketOff = !!(raceMode?.holding || raceMode?.pin || stage?.phase === 'count' || stage?.pin);
      // (Rapla's KART and SUPERMOTO, Martin 18 Dec 2026: "in rapla tracks, turn off tesla boost and flip when hot lap
      // ongoing": a SUPERMOTO lap is timed too, and on either track's ground no thrust is had towards the line either,
      // so no lap starts already boosted. Audru's rallycross keeps them: its board's best laps are the Rocket's, driven
      // with them, he: "perhaps some records had used it, let it be perhaps there if yes")
      ctl.flipOff = flipOff = !!(raceMode?.ghost || race?.running || stage?.running || velo?.running
        || (RAPLA && (rx?.running || race?.near || rx?.on)) || ((HML || RIGA || RX_FAR) && (rx?.running || rx?.on)) || speedLap?.running || speedLap?.on || rocketOff);
      // (Ahvenisto's drift runs: THRUST is his there, the laps' clocks beside one or not, and gives no points: src/race/ahvdriftlap.js)
      runThrust = !!driftRuns?.thrust && !raceMode?.ghost && !rocketOff;
      ctl.boostOff = flipOff && !rocketOff && !runThrust;
      if (driftRuns?.noFlip) ctl.flipOff = flipOff = true;
      if (ctl.flip && !flipWas && flipOff && mode === 'drive' && !watch?.active) hud.note(flipWhy(), 1600);
      else if (ctl.boost && !boostWas && ctl.boostOff && mode === 'drive' && !watch?.active) hud.note(flipWhy('THRUST'), 1600);
      flipWas = !!ctl.flip; boostWas = !!ctl.boost;
      // (no quick refill under ?off=100 any more: Martin 27 Nov, "so it will behave the same as prod will"; it was 2 s)
      if (raceMode?.pin || stage?.pin) refillTank(car.spec.id);
    }
    if (mode === 'drive' && !watch?.active) {
      // (on a tower's lift, src/world/towerlift.js: gas and brake are the lift's, the car is carried)
      const liftBusy = !!(raceMode?.pin || raceMode?.holding || stage?.pin || race?.running || stage?.running);
      const wheeled = !!skywheel?.before(car, board?.open || setup.isOpen ? idle : ctl, dt, liftBusy);      // (on Helsinki's SkyWheel the same way)
      const shot = !!raketti?.before(car, board?.open || setup.isOpen ? idle : ctl, dt, liftBusy);
      const lifted = !!tower?.lift.before(car, board?.open || setup.isOpen ? idle : ctl, dt, liftBusy) || shot || wheeled;      // (Linnanmäki's tower takes a car the same way: src/world/hel/raketti.js)
      car.analogIn = ctl === pads.state;     // (a pad's trigger or a wheel's pedal: the drag launch leaves the feathering to it, physics.js dragSlack)
      // (a velodrome race's penalty loop takes the car round instead of its physics: src/race/penaltyloop.js)
      if (!hopHolds() && !raceMode?.loopDrive(car, dt)) stepCar(car, board?.open || setup.isOpen || lifted ? idle : ctl, around(car), dt);
      // (the car's figures broke and the physics stood it back at its last whole spot, src/cars/physics.js saveCar:
      // the camera and the rest put round it as for R)
      if (car.saved > (car.savedSeen || 0)) { car.savedSeen = car.saved; stats.trouble('nan'); console.warn('car state was NaN: put back at its last good spot'); place({ x: car.x, z: car.z, yaw: car.yaw, y: car.y }, true); }
      carryOnTop(car);          // (up on another vehicle that moves: carried with it, src/cars/tops.js)
      towerLap?.update(car, dt);  // (written down for a terrace lap's replay before the lift counts the lap: towerlap.js)
      tower?.lift.after(car, dt);
      raketti?.after(car, dt);
      skywheel?.after(car);
      tower?.jump.after(car, dt, board?.open || setup.isOpen ? idle : ctl, liftBusy || !!raceMode?.ghost);   // (off the terrace: the parachute, the target)
      ermJump?.update(car, dt);
      ermMark?.update(car, dt);
    } else {
      // choosing a car: let it settle on its springs but not roll or creep away
      const x = car.x, z = car.z, yaw = car.yaw;
      stepCar(car, idle, around(car), dt);
      car.x = x; car.z = z; car.yaw = yaw; car.vx = car.vy = car.yawRate = 0;
    }
    // (the ERM jump board by the roof: on it, or there in the last two minutes, and not on a timed run)
    jumpBoard?.update(mode === 'drive' && !watch?.active && ermJump.ago < JUMP_SHOW_S && !(race?.running || stage?.running || raceMode?.holding || raceMode?.ghost));
    // (the terrace lap board up by the TV tower's terrace: on it, on its bridge or the lift's top part)
    towerBoard?.update(mode === 'drive' && !watch?.active && towerLap.near(car) && !(race?.running || stage?.running || raceMode?.holding || raceMode?.ghost), teletorn.lift.info().lapBest);
    // on the race grid: held on the spot until the lights go out (the wheels may spin)
    const pin = raceMode?.pin || stage?.pin || drag?.pin;
    if (pin) { car.x = pin.x; car.z = pin.z; car.yaw = pin.yaw; car.vx = car.vy = car.yawRate = 0; }
    lane?.update(car);
    // (a kickflip in flight, src/cars/thrust.js: the car is over the things it would knock into, which only
    // know where it is on the map, so for them it is far overhead; the others get the flight's plan once)
    // (low over the ground, at lift-off and coming down, it still knocks over what stands there)
    const hitCar = car.rocket?.flight && car.rocket.up > 1.5 ? Object.assign(aloft, car, { y: car.y + 100 }) : car;
    if (car.rocket?.launched) { mp.sendFlip(car.rocket.launched); car.rocket.launched = null; }
    // (a flight that met a house, a tree or a bank: the others stop flying its plan and see it fall)
    if (car.rocket?.crashed) { mp.sendFlip(null); car.rocket.crashed = false; }
    // (what our car knocks over and bumps into: not while it waits for a spectator)
    if (!watch?.active) {
      // (behind the menu and in the garage the others do not see our car, so nobody pushes it: it stays on the
      // start's spot until DRIVE finds it a free one)
      if (mode === 'drive') mp.collide(hitCar);
      if (mode === 'drive') railLines?.tick(hitCar, dt);      // (a tram or a train in its way)
      world.setTops('remote', mode === 'drive' ? mp.tops : []);
      trackside.collide(hitCar);
      props.update(hitCar, dt);
      updateShelters(hitCar, dt, audio);           // bus shelters: shattered glass, bent frames
      janese.update(hitCar, dt);
      aksi.update(hitCar, dt);
      karkna.update(hitCar, dt);
      if (orident.info()) orident.update(hitCar, dt, audio);          // (built: its glass corner breaks, every frame)
      if (sireli.tick) sireli.tick(hitCar, dt, audio);                 // Sireli 7a: the panes one drives through (src/world/sireliglass.js)
      (driveIns || malls)?.tick?.(hitCar, dt, audio);                  // a glass railing upstairs in a hall one drives into (src/world/tartu/halls.js)
      discgolf.update(hitCar, dt);
      elva.tick?.(camera);                                            // the man on the terrace of Elva 35b (src/world/elvabuilder.js)
      updateFences(hitCar, dt, audio);                             // breakable picket fences (Jakobi to Lai turn, Veski 20): src/world/breakfence.js
      pirita?.tick(hitCar, dt, audio, car);
      hmlTrack?.tick(hitCar, dt, audio, car);                        // the tyres and posts beside Ahvenisto's rallycross (src/world/hml/rxside.js)
      vantaa?.tick(hitCar, dt, audio, car);                          // Vantaa's 2,100 stacks of tyres (src/world/hel/vantaatyres.js)
      thunder?.tick(hitCar, dt, audio, car, mp.remotes());           // Helsinki Thunder's tyres and cones (src/world/hel/thundertyres.js)
      bikernieki?.tick(hitCar, dt, audio, car, { lap: !!race?.running, run: !!driftRuns?.loop, drift: !!driftRuns?.on });                      // Biķernieki's free stacks of tyres (src/world/riga/biktyres.js)
      speedway?.tick(car, dt);                                      // the speedway's tapes and cones (src/world/riga/speedway.js)
      rplKart?.tick(hitCar, dt, audio, car);                         // Rapla's wrapped tyre bundles shoved about (src/world/rpl/wraps.js)
      rxPlace?.tick(hitCar, dt, audio, car);                         // the Audru rallycross's lorry tyre walls giving (Pärnu)
      audruPlace?.huts(hitCar, dt, audio);                           // the Audru circuit's marshal posts broken by our car (Pärnu)
      tartuPronksi?.tick(hitCar, dt, audio);                         // the bollards by the tram strip at the junction by Stockmann (Tallinn)                           // the Pirita lap's tyre walls giving, the bridge's bollards flying (Tallinn)
      teletorn?.tick(hitCar, dt, audio);                             // the TV tower's glass breaking: the gateway's, the storey's up on the terrace
    } else { const L = seenTrack(); if (L) { hmlTrack?.look(L); bikernieki?.look(L, dt, car); } }      // (what stands there for the watched car's track alone)
    // (a replay's slider being slid, src/spectate.js: nothing new is streamed in round each still frame it shows)
    const scrubbing = !!watch?.scrubbing;
    warmer.scope(() => parked.update(car, dt, scrubbing ? WF : camera.position));
    busStops?.update(scrubbing ? WF : WV || FD || car);
    vabadusLights.update(performance.now() / 1000);          // clock time: the lights fade at their own pace
    // The hand-made places build themselves when the car comes near. One at a time while driving: after one
    // has built (a long step), the others wait for later frames, and so does the queued work (src/jobs.js).
    // Three streets coming due in one frame used to be one freeze of their sum.
    // (the places build around the watched car while spectating: a copy, so nothing they do moves it)
    const placeCar = watch?.active ? Object.assign(spot, WF, { y: WV?.y ?? car.y }) : FD && !(drone.stays && (FD.x - car.x) ** 2 + (FD.z - car.z) ** 2 < 200 * 200) ? FD : car;
    if (!jobs.resting) {
      PLACES ||= RIGA ? [bikernieki, bikGate, speedway, between, helRails, helStations, helQuays, rigaRiver, railLines, pave, roadWear, remaster, tartuParts, rigaParts, rigaOld, rigaTimber, rigaPetals, prnYards, prnGreens, trackWoods, nature, fuel, stores].filter(Boolean) : HEL ? [alive, thunder, stadiumTower, raketti, helMetro, skywheel, helRails, helStations, railLines, helTunnels, helQuays, pave, roadWear, remaster, tartuParts, prnYards, prnGreens, vantaa, trackWoods, nature, fuel, stores].filter(Boolean) : HML ? [alive, rplShade, hmlTrack, hmlTown, hmlWalks, hmlKerbs, roadWear, remaster, hmlParts, trackWoods, nature, fuel].filter(Boolean) : RAPLA ? [roadWear, tartuKerbs, tartuParts, tartuMarks, remaster, prnYards, prnGreens, rplShade, rplKart, rplSm, rplHome, rplGreen, trackWoods, ...rplTown, fuel, stores].filter(Boolean) : PARNU ? [remaster, tartuKerbs, roadWear, tartuParts, prnYards, prnGreens, audruPlace, rxPlace, trackWoods, prnHome, prnPits, prnPaddock, prnEntry, audruFar, prnBeach, prnMud, prnOldTown, prnCentre, prnRiver, prnRuutli, prnAkadeemia, prnKuninga, prnLouna, prnNikolai, prnLounaEast, prnSupeluse, prnTammsaare, prnPuha, prnRaekoda, prnRuutliEast, prnRiiaMnt, prnPapsaare, prnHaigla, prnPortArtur, prnLai, prnVillas, prnPlaces, prnKuursaal, prnSild, prnRaama, prnRaamaSild, prnPlaces2, prnFronts, fuel, stores].filter(Boolean) : !TARTU ? [pirita, tapaCross, trackWoods, remaster, pave, tartuKerbs, roadWear, tartuParts, prnYards, prnGreens, centreMarks, helRails, helStations, railLines, tramTunnel, cityWalls, raeplats, gates, toompea, castle, kiek, toomkirik, margareeta, kadriorg, kadripalace, kumu, lennusadam, patarei, iglupark, noblessner, marinas, noblessnerFronts, lauluvaljak, vabaduse, teletorn, piritaKlooster, linnahall, rocca, oleviste, niguliste, peetriKopli, laike, airport, fkKart, roccaKeskus, ulemisteKeskus, haabersti, kristiineKeskus, linnahallPark, piritaTee, pikakari, kadaka, tartuMntSide, peetriRow, laagri, kopliLiinid, ulemisteT1, velodroom, nommeTurg, selver, linnahallGate, linnahallAround, vegtind, ferries, peetriSelver, peetriNorth, fahle, sikupilli, jarvevana, estoniaPst, peetriEast, peetriSouth, ravala, kanga, liivalaia, tartuPronksi, fuel, stores].filter(Boolean) : [...(trackWoods ? [trackWoods] : []), ...[tartuKerbs, roadWear, tartuParts, tartuMarks, remaster, laululava, prnYards, prnGreens].filter(Boolean), fuel, toomeLine, pootsmani, pootsmani12, angerja, raekoda, kuuni, kuperjanovi, pepleri, kaubamaja, winbaum, keskus, keskusTee, { update: (c) => { if (!orident.info()) orident.update(c); } }, delta, malls, kvissentali, sireli, coop, jaaaeg, janeseMaja, arhitekti, elva, vanemuise, pepVan, korve, korve2, riia, teatri, kontserdimaja, korve3, korve4, haridus10, katoliku, katoliku2, veskiFronts, noela, raadi, raadi2, raadi3, raadi4, louna, louna2, louna3, louna4, louna5, turu, turu2, turu3, turu4, turu5, turu6, laiFronts, kaluri, riia2, riia3, riia4, riia5, riia6, riia7, ravila, ravila2, ravila3, isaJaPoeg, kuperjanovi2, astelpaju, ulikooli, kvissentali2, arukula, ulikooli2, road3, ulikooli3, ulikooli4, ulikooli5, ulikooliPaint, lennujaam, lennuakadeemia, ulenurme, narva, ulenurmeKonsum, ulenurmePaint, erm, kaupmehe, raadiManor, narva2, vaksali, narva3, narva4, narva5, narva6, narva7, raadiPark, raadiStart, aovere, aovere2, aovere3, aoverePaint, rehetare, rattasepa, stores];
      if (driveIns && !PLACES.includes(driveIns)) PLACES.push(driveIns);
      if (vanamoisa && !PLACES.includes(vanamoisa)) PLACES.push(vanamoisa);
      if (portal && !PLACES.includes(portal)) PLACES.push(portal);
      if (tapaRails && !PLACES.includes(tapaRails)) PLACES.push(tapaRails);
      if (EE_MORE && !eePlaces) { eePlaces = [nature, alive, rigaOld, rigaTimber].filter(Boolean); for (const P of eePlaces) if (!PLACES.includes(P)) PLACES.push(P); }      // (what the Estonian cities got later: src/cities/estonia.js)
      if (drone?.stays && !watch?.active) placesByCar(FD);
      for (let k = 0; k < PLACES.length; k++) {
        const b0 = performance.now();
        const P = PLACES[(placeAt + k) % PLACES.length];
        // (a Tallinn place's colours go pastel while its own work runs, src/world/pastel.js; the velodrome is
        // tuned by hand in its own right)
        pastel.on = !TARTU && P !== velodroom && P !== linnahallGate;
        jobs.place = true;                               // (what it queues is done before the car is put across the map: finishPlaces)
        try { warmer.scope(() => P.update(placeCar)); } finally { pastel.on = jobs.place = false; }
        if (jobs.live && performance.now() - b0 > 6) { placeAt = (placeAt + k + 1) % PLACES.length; jobs.rest(); break; }
      }
    }
    skids.update(car);
    skids.updateOthers(mp.remotes(), WV || FD || car);
    smoke.update(car, dt, mode === 'drive', mp.remotes());
  } else smoke.update(null, dt, false, mp.remotes());
  nature?.frame(WV || FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());
  roadWear?.frame(WV || FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());
  plumes.update(mode === 'drive' && !watch?.active ? car : null, mp.remotes(), camera.position, dt);
  // (a spectator sends no position: the others do not see the parked car meanwhile)
  const n0 = performance.now();
  if (drone) longLens(camera, drone.on, SCENE_T0);          // (cars have their whole look from further off through the drone's long lens)
  mp.update(car, dt, mode === 'drive' && !watch?.active);
  tower?.lift.show(mp.remotes(), car);      // (the others' cars up the TV tower's lift get a platform under them)
  raketti?.show(mp.remotes(), car);
  skywheel?.show(mp.remotes(), car, dt, mode === 'drive' && !watch?.active);
  warmer.scope(() => kudos.update(dt));   // (held unseen while a new small picture and its drawing are made ready)
  watch?.frame(dt);
  // counted for race votes by the same rule as the online list: on the map, page in view (off the map
  // for 30 s still counts, see AWAY_S; a racer before the lights counts from the garage too)
  mp.setDriving(((mode === 'drive' && !document.hidden && !watch?.active) || !!raceMode?.holding) && !stageBusy(), stageBusy());
  mp.setWhere(document.hidden ? 'away' : watch?.active ? 'watch' : mode === 'drive' ? 'map' : 'garage', watch?.id || '');   // (the menu is the garage)
  // a car left standing with nobody at the controls: a countdown, then the garage (src/idlepark.js)
  idlePark.update(mode === 'drive' && !watch?.active && !readyOn && !dropping && !respawning, drone?.flying ? idle : ctl, pads.acted(), !!(raceMode?.holding || raceMode?.pin || stage?.pin || stage?.phase === 'count'),
    idleAlways || !!mp?.tight || alwaysJudged(car.spec.id));
  restCheck();
  raceMode?.update(car, dt);
  tyreDefaults();
  people.update();
  // (who drag races at Ülenurme now: desktop's column on the right, the phone's line over the online list, the pill's count)
  if (dragLive) { dragLive.update(mode === 'drive' && mp.online && drag.phase !== 'tree' && drag.phase !== 'run'); dragPill(); }
  const netMs = performance.now() - n0;       // (the other players' part of the frame, for the hitch account)
  if (bigmap.isOpen && mp.count && (mapTimer -= dt) <= 0) { mapTimer = 0.5; bigmap.redraw(); }

  if (mode === 'drive') {
    // remember safe ground
    histTimer -= dt;
    if (car.inWater && !wetAt) { wetAt = { x: car.x, z: car.z, t: car.time - car.waterTime }; stats.count('water'); waterPlunge(car); }
    else if (!car.inWater) wetAt = null;
    // (a crash that ends on the roof, cars/crash.js: R then goes back to before it, however long the car has lain there)
    // and on a timed lap or stage run every such crash is seconds, however the car lands (race.js, raadi.js)
    if (car.crash && wreckAt?.c !== car.crash) { wreckAt = { x: car.crash.x, z: car.crash.z, t: car.crash.at, c: car.crash }; stats.count('roof'); if (race?.running) stats.lap('crash'); race?.crashed(); if (stage?.running) stats.stage('crash'); stage?.crashed(); }
    else if (!car.crash) wreckAt = null;
    // (up on a house's roof, where the walls are below the car: a spot there is one to be put back on, the first
    // R; see goLastSpot)
    const onRoof = histTimer <= 0 && car.onHigh && !car.inWater && !car.airborne && !car.tip && !car.tipped && !car.crash
      && roofLevel(world, car) !== null;
    if (histTimer <= 0 && !car.inWater && !car.airborne && car.surface !== SURFACE.WATER && (onRoof || around(car).sdfAt(car.x, car.z) > 1.6)) {
      histTimer = 0.5;
      // (standing still adds nothing: the list then reaches further back along the route)
      const last = history[history.length - 1];
      if (!last || Math.hypot(car.x - last.x, car.z - last.z) > 3) {
        history.push({ x: car.x, z: car.z, yaw: car.yaw, y: car.y, t: car.time, roof: onRoof });
        if (history.length > 120) history.shift();
      }
    }
    $('#sunk').classList.toggle('hidden', !car.sunk);   // gone again if the car drifts out onto land
    // 0-100 stopwatch
    const kmh = speedKmh(car);
    // (the Rocket's from a foot of rollout, as Tesla times its cars: the clock starts once it has rolled 0.3 m from
    // where it stood, Martin 27 Nov: "show 0-100 time for tesla on the screen with rollout, but only for tesla"; the
    // toast does not say so: "remove the rollout text part from the toast")
    const rollout = car.spec.id === 'rocket' ? 0.3048 : 0;
    if (kmh < 1 && (!launch || launch.t === null)) launch = { t: null, done: false, x: car.x, z: car.z };
    if (launch && !launch.done) {
      if (launch.t === null) { if (kmh > 1.5 && car.throttle > 0 && !car.reversing && Math.hypot(car.x - launch.x, car.z - launch.z) >= rollout) launch.t = 0; }
      else {
        launch.t += dt;
        if (car.throttle < 1 || car.inWater) launch = null;
        else if (kmh >= 100) { launch.done = true; hud.toast(`0–100 KM/H · ${launch.t.toFixed(1)} S`); }
      }
    }
    if (launch?.done && kmh < 1) launch = null;
    ways?.frame(car, carId, s0Short(), inpNow(), dt, seenTrack());        // (Ahvenisto's rallycross clock with it, before the circuit's)
    race.update(car, carId, s0Short(), inpNow());
    if (driftRuns) { driftRuns.update(car, carId, s0Short(), inpNow()); if (driftRuns.shown || driftRuns.armed) driftT = performance.now(); }
    if (RIGA && driftRuns) driftLast = lastDrift();
    if (rx) {
      if (!HML) rx.update(car, carId, s0Short(), inpNow());
      if (!speedLap?.running) tyreNag(rx.running && !watch?.active, car.surface);
      const on = HML ? ways.on : (rx.on || rx.running) && !race?.running && !(RIGA && driftRuns?.drifting);
      if (on !== onRx) { onRx = on; document.body.classList.toggle('onrx', on); }
      // (for H, audruBack: the rallycross's own part, or the circuit's road well away from it; neither where they meet or
      // share, nor round the spawn. Its clock runs only while driving: the garage's minutes do not count)
      audruT += dt * 1000;
      const at = audruPart(car.x, car.z);
      if (at === 'rx') rxAt = audruT;
      else if (at === 'circuit') circAt = audruT;
    }
    if (speedLap) { speedLap.update(car, carId, s0Short(), inpNow()); if (speedLap.running) tyreNag(!watch?.active, car.surface, null); }
    if (rx) trackHalos();
    if (velo) {
      velo.update(car, carId, s0Short(), inpNow());
      const on = velo.on || velo.running;
      if (on !== onVelo) { onVelo = on; document.body.classList.toggle('onvelo', on); }
      if (on || veloOval(car.x, car.z)) veloAt = performance.now();
      // (put onto the back straight before the velodrome had built itself: again on its bank once it has)
      if (veloRedo && velodroom?.info().built) { veloRedo = false; place(veloSpawn()); veloAt = performance.now(); }
      if (veloGridRedo && velodroom?.info().built) { veloGridRedo = false; if (raceMode?.pin) place(raceMode.pin, true); }
      // (racing on the velodrome, coming up to the line: the laps to go on its arch; src/world/tln/velodroom.js signFor)
      if (velodroom) {
        const vr = raceMode?.veloRace && raceMode.velo;
        let row = -1;
        if (vr && !vr.done) {
          const w = veloWhere(car.x, car.z);
          if (w.v > 0 && w.u > -70 && w.u < VELO_FIN_U + 1) {
            const left = VELO_RACE.laps - vr.laps - 1;
            row = !vr.started ? 0 : left <= 0 ? 5 : left === 1 ? 4 : Math.max(1, 5 - left);
          }
        }
        velodroom.lapSign(row);
      }
    }
    stage?.update(car, carId, s0Short(), dt, inpNow(), watch?.focus);   // (and the stage round a car being watched)
    drag?.update(car, dt, watch?.focus);
    audruPlace?.cones(watch?.focus ? null : car, dt, () => mp.players());   // (the Audru circuit's cones: knocked by any car near)
    hmlTrack?.cones(watch?.focus ? null : car, dt, () => mp.players());    // (Ahvenisto's drift layout's cone)
    hmlTrack?.litter(watch?.focus || FD || car, watch?.focus ? null : car, dt, mp.remotes());   // (dust, rubber and stones off its line: src/race/litter.js)
    audruPlace?.marshals(watch?.focus || car, dt, () => mp.players());   // (its marshal posts' flag panels: yellow before a stopped car)
    rxPlace?.ridges(watch?.focus ? null : car, dt, () => mp.players());    // (the Audru rallycross's cut markers: pushed or driven over)
    rplSm?.ridges(watch?.focus ? null : car, dt, () => mp.players());     // (and Rapla's supermoto loop's, inside its second bend)
    prnPaddock?.garages(watch?.focus ? null : car, dt, model?.group);   // (the Audru pit garages' doors open before a car heading in)
    // (come over from the other city after a yes to its challenge: said once driving and online, src/race/dragcall.js)
    if (dchKey && drag && mode === 'drive' && mp.online && !readyOn) { mp.dragSend({ t: 'drag', op: 'chin', k: dchKey }); dchKey = ''; drag.expectCall(6000); }
    // (the drag strip's timeslip goes with the car until its ✕, or until a timed lap, a stage run or a race starts: Martin 27 Nov)
    if (race?.running || stage?.running || raceMode?.ghost) drag?.closeSlip();
    cityCounts();
    if (stage) trackPills();
  }
  // (the last drag races' chip: driving at the strip, off its line and runs, with nothing else in its place top left)
  if (dragRpKey) dragReplaySend();
  dragHist?.update(!isTouch && mode === 'drive' && atDrag() && !watch?.active && (drag.phase === 'off' || drag.phase === 'done') && !board?.open && !document.body.classList.contains('racelist'));
  stats.frame({ mode, dt, raw: rawDt, felt, car: carId, x: car.x, z: car.z, kmh: Math.abs(speedKmh(car)), inp: inpNow(), view: camView, gfx: gfx.level, others: mp.count, lapCp: race?.passed ?? -1,
    from: gapFrom, fz: lastFrame, uneven: hitches.uneven, held: steadyPace.extra > 0, doing: raceMode?.ghost ? 'race' : stage?.running || stage?.phase === 'count' ? 'stage' : race?.running ? 'hotlap' : 'free',
    // (on the clock: a Majoraadi run from green, a Toomemägi lap, the same in an online race, the TV tower's terrace lap
    // from 10 Dec 2026; time and km on /stats)
    run: stage?.running ? 'stage' : velo?.running ? 'velo' : speedLap?.running ? 'speed' : rx?.running ? (RIGA && raceMode?.ghost ? 'race' : 'rx') : race?.running ? (raceMode?.ghost ? 'race' : 'lap') : teletorn?.lift?.lapOn() ? 'tower' : '' });
  // short hitches (src/hitches.js): was the frame before late, and what was it busy with
  // (since: the time since the drive began or the car was last put somewhere, a race's grid or a stage's start)
  const hit = hitches.frame(rawDt * 1000, felt, lastFrame, { others: mp.count, since: driveT ? (t0 - Math.max(driveT, openT, placedAt || 0)) / 1000 : 0 }, perCall, every);
  // (and AUTO, where the card cannot be timed, takes a row of card hitches for a rung too heavy: src/quality.js rough)
  if (hit?.why === 'card') { const ch = gfx.rough(gpuTimer.ms); if (ch) console.info(`graphics level ${ch.from + 1} -> ${ch.to + 1} (${ch.why === 'rough' ? 'hitches from the graphics card' : 'the step down for card hitches bought nothing'})`); }
  lastFrame.net = netMs; lastFrame.car = 0;

  // ---- car visuals
  const s = car.spec;
  const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
  const off = car.a - s.wheelbase / 2;
  model.group.position.set(car.x + fx * off, car.y, car.z + fz * off);
  // (the wheels stay on the ground while the body leans over them on its springs, drawing only: src/cars/suspension.js;
  // and s.bodyLean: how much of that lean is drawn, for a car that should look stiffer than its physics leans. Only on
  // its wheels, susK: in the air, tipping, thrown over or in water the body is drawn as the physics has it)
  susK = settleShare(susK, !car.airborne && !car.landOn && !car.tipped && !car.crash && !car.inWater, dt);
  const leanP = car.pitch - car.groundPitch, leanR = car.roll - car.groundRoll, cut = (1 - (s.bodyLean ?? 1)) * susK;
  model.group.rotation.set(car.pitch - cut * leanP, -car.yaw, -(car.roll - cut * leanR));
  settFeel(world, car, model.group, dt, susK);               // (an old street of stone makes it tremble: src/world/settfeel.js)
  const w = model.wheels;
  settleWheels(w, -leanP * (1 - cut) * susK, leanR * (1 - cut) * susK, car.steer);
  w.fl.spin.rotation.x = w.fr.spin.rotation.x = -car.wheelSpinF;
  w.rl.spin.rotation.x = w.rr.spin.rotation.x = -car.wheelSpinR;
  if (mode === 'drive' && !dropping && !respawning) ownCarDrawn();
  model.setLights({ brake: car.brake > 0, reverse: car.reversing, headlights: true });
  lightOwn();
  if (model.bonnet) bonnetView(model, car, dt, scene, world, audio.panel);   // (the Focus WRC's bonnet: src/cars/bonnet.js)
  // a diesel with a failing DPF sooting up its tail: clean at the start, bad by 5 km, clean again on a respawn
  if (s.dpfSmoke && model.setSoot) {
    if (mode === 'drive') car.sootKm = (car.sootKm || 0) + Math.abs(car.vx) * dt / 1000;
    model.setSoot(0.95 * (1 - Math.exp(-(car.sootKm || 0) / 2.2)));
  }

  // ---- camera (tg: the car it follows, ours or, spectating, the watched one)
  const tg = WV || car;
  if (WV && watch.takeSnap()) { camYaw = tg.yaw; camSnap = true; droneYaw = tg.yaw; droneDir.set(Math.sin(tg.yaw), -Math.cos(tg.yaw)); camSwoop = 0; }
  const speed = Math.hypot(tg.vx, tg.vy);
  if (mode === 'drive') {
    driveCam(tg, speed, dt, rawDt, WV);
    if (drone) droneFrame(dt, rawDt);
  } else if (intro) {
    introFocus = intro.step(dt, camPos, camLook);
    camera.position.copy(camPos);
    camera.fov = isTouch ? 52 : 55;
  } else {
    menuAngle += dt * 0.16;
    const a = car.yaw + Math.PI + Math.sin(menuAngle) * 0.85;   // sweep around the rear three-quarters
    const cs = s.cam || {}, r = 7.4 + (cs.menu ?? 0);
    camPos.set(car.x + Math.sin(a) * r, car.y + 1.9 + (cs.menuUp ?? 0), car.z - Math.cos(a) * r);
    camLook.set(car.x, car.y + 0.75 + (cs.menuLook ?? 0), car.z);
    camera.position.copy(camPos);
    camera.fov = isTouch ? 40 : 46;
  }
  const tv = mode === 'drive' ? tunnel : 0;
  if (Math.abs(tv - tunnelShown) > 0.004) { tunnelShown = tv; tunnelEl.style.opacity = tv.toFixed(3); }
  // (a drag race's action replay: its own cameras, src/race/dragreplay.js)
  const dv = mode === 'drive' && WV ? dragView() : null;
  if (dv) { camera.position.fromArray(dv.pos); camLook.fromArray(dv.look); camera.fov = dv.fov; tunnel = 0; }
  if (window.__cam) { camera.position.fromArray(window.__cam, 0); camLook.fromArray(window.__cam, 3); camera.fov = window.__cam[6] ?? 55; }   // test hook
  camera.updateProjectionMatrix();
  camera.lookAt(camLook);
  if (flyIn) {
    // turn from the drone's view to the chase view a little ahead of the move, so the car is in frame on arrival
    camera.quaternion.slerpQuaternions(flyIn.q0, flyQ.copy(camera.quaternion), smooth(Math.min(1, flyIn.t / 0.8)));
    if (flyIn.t >= 1) flyIn = null;
  }

  // ---- world updates
  { const f = intro ? introFocus : dropTo && !watch?.active ? dropTo : WF; placeLook?.frame(f.x, f.z); placeHaze(f.x, f.z); }      // (the haze of the place the map is loaded round: see HAZE)
  portal?.frame(WV || FD || car, dt);
  bikGate?.frame(WV || FD || car, mode === 'drive' && !watch?.active && !readyOn && !dropping && !respawning && !barOrGhost() ? car : null, dt);
  lookFlow(dt, WV || FD || car);
  lookSun();
  skyRaysPut();
  mistLightPut();
  sky.position.copy(camera.position);
  sky.material.uniforms.uTime.value = elapsed;
  motes?.update(camera, elapsed, world);
  skyClouds?.update(camera, elapsed, scene.fog.far, world); newSky?.update(camera, elapsed, world, sky); if (drone) lensMistAt(camera, drone.sight); groundMist?.update(camera, elapsed, world, lensMist); midMist?.update(camera, elapsed, world, lensMist); pondMist?.update(camera, elapsed, world);
  if (north) northFrame(dt, elapsed);
  if (RAYS_ANEW) sunRays.update(camera, world, intro ? introFocus : WF, jobs.live); else sunRays?.update(camera, world);
  sunRays?.cloudBeams(skyClouds, camera, midMist);      // (beams under the clouds towards the sun: after both are placed)
  if (CAR_AO.value.y > 0) carAOPut();
  if (ROOM_LIGHT) roomLightFrame(WV || car, world, dt, !!reflect?.on && reflect.holds);
  if (SHEEN_RICH) dapplePut();      // (the dapple and the clouds' shadows on the ground: after the clouds are placed)
  splash?.update(mode === 'drive' && !watch?.active ? car : null, world, dt);
  if (plunges !== splash) plunges?.update(RAIN && mode === 'drive' && !watch?.active ? car : null, world, dt);
  if (carWet && mode === 'drive' && !watch?.active) carWet.update(car, world, splash || (RAIN ? plunges : null), dt);
  if (rigaPetals) rigaPetals.drive(watch?.active ? WV || car : FD || car, mp.remotes(), dt);
  if (speedway) speedway.drive(watch?.active ? WV || car : FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());      // (the speedway's loose stones: src/world/riga/speedloose.js)
  if (tapaCross) tapaCross.drive(watch?.active ? WV || car : FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());      // (its loose clods: src/world/tln/tapaclods.js)
  if (bikernieki) bikernieki.drive(watch?.active ? WV || car : FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());      // (the rubber beside its worn lines: src/world/riga/bikmarbles.js)
  if (thunder) thunder.drive(watch?.active ? WV || car : FD || car, mode === 'drive' && !watch?.active ? car : null, dt, mp.remotes());      // (leaves and litter along its walls, iron in its road)
  if (rainbow) rainbow.update();
  if (LIGHT_LOOK) lowLightUpdate(camera.position, props ? props.heads : NO_HEADS, dt);
  if (lampLight) lampLight.update(camera.position, world, props ? props.heads : NO_HEADS, dt, ambience ? ambience.gust : 1);
  if (wetStreaks) wetStreaks.update(Math.min(1, DAMP.rain.value) * wetMirror.streak, camera.position, world, props ? props.heads : NO_HEADS, Math.floor(scene.fog.far), dt);
  if (ambience) ambienceFrame(dt);
  railLines?.frame((mp ? mp.serverNow() : Date.now()) / 1000, rawDt, camera, scene.fog.far);      // (the trams and trains where they are at this second)
  carShade?.update(world, mode === 'loading' || (dragRp && watch?.id === '~replay') ? null : car, mp?.bodies() || NO_CARS, parked, camera.position, lights.sunOffset, sunShade(), !isTouch, model?.wheels, railLines?.under);
  if (carLights) carLightsFrame(dt);
  sunFrame(dt, intro ? camLook : FD ? drone.aim : tg, intro ? null : camera);      // (the box of the sun's shadow: src/sunbox.js)
  water.update(elapsed);
  edge.mat.uniforms.uCam.value.copy(camera.position);
  edge.mat.uniforms.uTime.value = elapsed;
  // less detail at speed: the leafy trees nearer, small far things left out (src/speedcut.js)
  speedCutStep(rawDt);
  calmInStep();
  fineStep(); fastPut();
  updateTrees(elapsed, camera.position);
  kuuni?.frame(dt, camera);                       // the Anderson's hologram turns to the camera
  tileTimer -= dt;
  if (tileTimer <= 0) {
    tileTimer = 0.25;
    // (between scans, while the city is being built: one canvas let go a quarter second, two while over 40 MB
    // wait their turn. It was three at once, once a second: a car through the centre at Rocket speed had
    // pictures painted faster than that and an iPhone 13 reloaded, 28 Nov 2026; one at a time is also the
    // smaller hitch)
    if (shrinker && jobs.live && shrinkTick % 4 !== 3) shrinker.settle(shrinker.held > 40e6 ? 2 : 1);
    if (++shrinkTick % 4 === 0) {
      // (once a second: what the city streamed in since)
      if (shrinker) shrinker.scan(scene, jobs.live ? (shrinker.held > 40e6 ? 2 : 1) : Infinity, WF.x, WF.z, mode === 'drive' && !flyIn ? camera : null);
      else if (liteLate && mode === 'drive' && gfx.auto && lowRung()) {
        // a desktop that auto graphics has kept below full sharpness for 20 s: small pictures from now on
        lowSince ||= performance.now();
        if (performance.now() - lowSince > 20000) { shrinker = createPhoneTextures(renderer, { perScan: 3 }); liteWhy = 'slow in this drive'; console.info('Light mode: small pictures from now on (slow in this drive)'); }
      } else lowSince = 0;
      // (and the mark for the next start: extra low after 20 s of a drive on the two lowest levels, the
      // full game again after a minute at full sharpness; see xlow at the top. Only where the pictures still come too seldom
      // there: since 24 Dec 2026 a small chip starts low, and may hold its rate there with the city's own look)
      if (!isTouch && gfx.auto && mode === 'drive' && !navigator.webdriver) {
        const lv = gfx.levels[gfx.level], now = gfx.level <= 1 && gfx.meter.frame > 19 && !gfx.capped ? 1 : lv && lv.dpr >= 1 ? -1 : 0;
        xlowRun = now === xlowWas ? xlowRun + 1 : 0; xlowWas = now;
        try {
          if (now === 1 && xlowRun === 20 && !stored(XLOW)) localStorage.setItem(XLOW, '1');
          if (now === -1 && xlowRun === 60 && stored(XLOW)) localStorage.removeItem(XLOW);
        } catch {}
      }
    }
    if (!jobs.resting) {
      const b0 = performance.now();
      warmer.scope(() => { trackside.update(WF.x, WF.z); trackKerbs.update(WF.x, WF.z); if (drone?.stays) { trackside.update(car.x, car.z); trackKerbs.update(car.x, car.z); } });
      if (jobs.live && performance.now() - b0 > 6) jobs.rest();
    }
    let sh = null;                 // (the Majoraadi stage's hold: see groundHold)
    if (intro) world.update(introFocus.x, introFocus.z, loadR(), loadR() + 500, keepStage({ x: car.x, z: car.z, r: 300 }));
    // (spectating: around the watched car, and a little around our own, which is where we come back to)
    // (a phone, Martin 2 Dec 2026: "the player's own world is loaded and then watching loads even more ... the older
    // iphones might start restarting". It holds one place at a time: our own surroundings stay only until the camera
    // is on the watched car, then they are let go as after a jump across the map, and GETTING READY brings them back)
    else if (watch?.active) world.update(WF.x, WF.z, loadR(), loadR() + 500, isTouch && watch.away && !WATCH_KEEP ? null : { x: car.x, z: car.z, r: 300 });
    else if (FD) world.update(FD.x, FD.z, loadR(), loadR() + 500, { x: car.x, z: car.z, r: 300 }, (sh = groundHold()) ? sh.pts : null, !!sh?.keep, null, drone.stays ? { x: car.x, z: car.z, r: 350 } : null);      // (the drone's way: round it, a little round the car, and what a lap keeps)
    // (a jump on its way: the map round where the car goes, which is made ready meanwhile, see sendAhead; round the car
    // it would let that go again the moment it was loaded)
    else if (dropTo) world.update(dropTo.x, dropTo.z, loadR(), loadR() + 500, { x: car.x, z: car.z, r: 300 });
    else world.update(car.x, car.z, loadR(), keepR(), keepStage((flyIn && { x: flyIn.from.x, z: flyIn.from.z, r: 700 }) || dropHold), !flyIn && (sh = groundHold()) ? sh.pts : null, !!sh?.keep, HML ? loadAhead() : null);
    // (the Pirita hotlap's hold keeps the map squares only: its sharp ground kept round the whole lap was 290 MB more on
    // the graphics card, for pictures that otherwise come back one a frame as the car nears them)
    if (HAZE && params.get('groundlod') !== '0') terrain.setLodHaze(hazeEnd);      // (coarser ground sooner under a place's own haze, terrain.js)
    if (GROUND_REACH) terrain.setReach(hazeEnd, hazeNow);      // (and the sharp photos no further than the haze shows them)
    { const gh = watch?.active ? null : sh || groundHold(); terrain.update(watch?.scrubbing ? WF : camera.position, gh?.keep ? gh.ground : gh, renderer.domElement.height); }      // (a replay's slider being slid: see parked above)
    for (const s of world.sectors.values()) if (s.tree) s.tree.setNear(s.d < 260);
  }
  // the frame's building: once the browser has taken the picture (buildAfter, at this frame's end); here only where it is as it was, or the last
  // one never came to its turn
  // (pace: the usual frame time, not the last frame's. It follows a longer frame by a quarter at most, so
  // one late frame does not make the next one's share bigger and later still: in the check of 21 Nov two
  // 2048 px pictures went to the card in the frame after a long one, 150 ms.)
  pace = Math.max(4, pace + (Math.min(200, rawDt * 1000, pace * 1.25) - pace) * 0.05);
  buildHere = !BUILD_LAST || !built;
  if (buildHere) buildStep();
  built = false;
  lastFrame.did = lastFrame.draw = lastFrame.progs = lastFrame.tex = 0;
  hudTimer -= dt;
  // (spectating: the watched car's speed, revs, street and minimap)
  const hc = watch?.view || car;
  if (hc !== car && hc.spec !== watchSpec) { watchSpec = hc.spec; hud.setCar(hc.spec); }
  if (mode === 'drive' && hudTimer <= 0 && !bigmap.isOpen) { hudTimer = 0.06; hud.update(FD && !WV && !drone.stays ? FD : hc); }
  if (mode === 'drive') hud.needle(hc, dt);
  showPedals();
  rocketUi.update(mode === 'drive' && !watch?.active ? car : null, rocketOff, flipOff, runThrust);
  audio.update(car, mode === 'drive' && !bigmap.isOpen && !watch?.active);
  audio.updateRemotes(mp.remotes(), camera, mode === 'drive' && !bigmap.isOpen);
  audio.updateSpace(around(car), car, camera, dt, mode === 'drive' && !bigmap.isOpen && !watch?.active, drone ? drone.ears : 0);

  if (CALM) calmFrame();                         // (a phone's graphics programs, a few at a time)
  if (photos?.update(camera, dt)) {
    const hideTrees = photos.mix > 0.5 && params.get('phtrees') !== '1';   // the photo has the real trees in it
    for (const s of world.sectors.values()) if (s.tree) s.tree.group.visible = !hideTrees;
    treesHidden = hideTrees;
    photos.render(scene, camera, model.group);
    if (mode === 'drive') drawnSincePlaced++;
  } else if (((gmap && menuSlow) || awayPic) && mode === 'menu' && !still) {
    // (the other city's still picture is behind the garage: nothing to draw, see awayStill)
  } else if (bigmap?.isOpen && !dropping) {
    // (the city map covers the whole screen: nothing drawn behind it, so a drag on a phone has the processor and the
    // graphics card to itself, Martin 1 Dec 2026; a jump picked on it draws on as before while its spot is made ready)
  } else if (!still || (warm < WARM_FRAMES && world.ready(car.x, car.z) && (!CALM || calm?.clear) && (!warmGate || lag.behind === 0) && (readyWait || ++warmSkip % 4 === 0))) {
    // (behind the phones' still menu picture nothing is drawn, but for the warm-up frames: see WARM_FRAMES)
    const far = camera.far;
    if (still) { warm++; careful?.begin(); camera.far = 25 + (far - 25) * (warm / WARM_FRAMES) ** 2; camera.updateProjectionMatrix(); }
    if (treesHidden) { treesHidden = false; for (const s of world.sectors.values()) if (s.tree) s.tree.group.visible = true; }
    adViews?.update(camera, rawDt, mode === 'drive' && !document.hidden && !bigmap.isOpen);   // the adverts seen (src/adviews.js)
    const d0 = performance.now(), progs0 = renderer.info.programs?.length || 0, tex0 = renderer.info.memory.textures;
    if (shrinker?.wake()) sentNow++;               // a picture of a place the car is coming back to (phonetex.js; counted as sent)
    helTunnels?.look(camera);                      // a tunnel's pieces in view, and how far inside one the camera is (src/world/hel/tunnels.js)
    onePass(scene);                                // see-through sheets in one go (src/still.js)
    firstDrawings();
    groupCull.frame();
    gpuTimer.begin();
    if (drag?.photoDue) drag.takePhoto(renderer, scene, dragPhotoCars, look);     // (the drag strip's photo finish: before the frame, src/race/drag.js)
    haze.begin(camera, scene.fog);                 // what the haze hides wholly is not drawn (src/still.js)
    // (a drag race's replay: our own car, parked meanwhile, out of the picture; the replay has it)
    const meOff = !!dragRp && watch?.id === '~replay' && model.group.visible;
    if (meOff) model.group.visible = false;
    try {
      // (the water's pieces ask the card whether the frame showed any of them: the true mirror is drawn for those only)
      if (waterMirror) waterMirror.seeing = true;
      if (occlusion) { occlusion.frame(rawDt); occlusion.seeing = true; }
      if (weighOff.shadow || gfx.rests) { renderer.shadowMap.autoUpdate = false; shadowCache?.idle(); } else shadowCache?.arm(dt, model.group, sentNow > 0 || carSent > 0, jobs.pending === 0 && !warmer?.waiting);
      try { drawScene(); } finally { if (waterMirror) waterMirror.seeing = false; if (occlusion) occlusion.seeing = false; if (!weighOff.shadow && !gfx.rests) shadowCache?.done(); firstDraws.done(); }
      // (the car's reflections: after the frame, one look round the car or a step of writing it down; the sky alone
      // while somebody else's car is watched, whose surroundings ours does not stand in; not in a frame that sent a
      // picture or a piece of a model to the graphics card: the look, a second drawing of the scene, waits a frame; nor in one whose
      // own work has left no room for it: `mirrorRoom`)
      if (reflect) { reflect.on = fxReflect && !watch?.active && !meOff && !weighOff.mirror; reflect.calm = eyeOn && camView === 'bumper'; reflect.frame(scene, car, dt, camera.far, lookRound, groundUnder, sentNow > 0 || carSent > 0 || !!shadowCache?.did, mirrorRoom()); if (HELD.m !== reflect.strength) poolGain(); }
      if (WATER_CLEAR) water.envAt(reflect?.holds ? reflect.at : null, 60, reflect?.wasAt);
      if (waterMirror) waterMirrorFrame(sentNow > 0 || carSent > 0 || !!shadowCache?.did, mirrorRoom());
    } finally { haze.end(); if (meOff) model.group.visible = true; }
    gpuTimer.end(lastFrame.did = cardWhat(progs0, tex0)); lastFrame.did |= sizeWhat();
    if (still || readyWait || !(++lagTurn % 12)) lag.mark();
    lastFrame.draw = performance.now() - d0;
    if (mode === 'drive') drawnSincePlaced++;
    lastFrame.progs = (renderer.info.programs?.length || 0) - progs0;
    lastFrame.pnames = lastFrame.progs > 0 ? shaderNames(progs0) : '';
    if (PIN_PROGS && (renderer.info.programs?.length || 0) !== pinnedN) pinPrograms();
    plainUniforms.frame();
    lastFrame.tex = renderer.info.memory.textures - tex0;
    part.draw += (lastFrame.draw - part.draw) * 0.05;
    if (still) { camera.far = far; warmDone(); }
    if (still && warm >= WARM_FRAMES && mode === 'menu') shadersReady();
  }
  if (readyWait) { showReady(); if (warmedUp() || performance.now() - readyWait > 40000) startDriving(); }
  carLike.frame(mode === 'drive' && !!mp);      // (the thumb over a player's car pointed at: this frame's camera)

  // ---- graphics quality follows the measured frame rate (src/quality.js)
  // (not judged: a tab coming back, the city loading after a jump, the phones' menu shot drawn at half rate)
  weighFrame(rawDt);
  if (weighing() || settle > 0 || intro?.fixed || still || menuSlow || (awayPic && mode === 'menu') || bigmap?.isOpen || !world.ready(car.x, car.z)) gfx.hold(1);   // (nothing is drawn behind the still menu picture)
  const jsMs = performance.now() - t0 + (buildHere ? 0 : builtMs);      // (the page's work a frame: with the last building done after one)
  lastFrame.js = lastFrame.all = jsMs;
  if (stats.on) lastFrame.heap = performance.memory?.usedJSHeapSize || 0;
  highDrive(rawDt * 1000);
  const ch = gfx.frame(rawDt * 1000, jsMs, cardTrust.wrong ? null : gpuTimer.ms, paceK, !!look && look.scale < 1, steadyPace.known ? 1000 / steadyPace.refresh : 0, steadyPace.known ? baseEvery : 0);
  ratesFrame(rawDt * 1000, BUILD_LAST ? gapJs : jsMs, every, capMs, steadyNow, !!ch);
  if (back) {
    back.n++; back.f += rawDt * 1000; back.js += jsMs; back.worst = Math.max(back.worst, rawDt * 1000);
    const since = performance.now() - back.at;
    if (since >= back.next) {
      console.info(`back in the tab +${Math.round(since / 1000)} s: ${(1000 * back.n / back.f).toFixed(0)} fps, game code ${(back.js / back.n).toFixed(1)} ms${gpuTimer.ms != null ? `, graphics card ${gpuTimer.ms.toFixed(1)} ms` : ''} of ${(back.f / back.n).toFixed(1)} ms a frame, worst ${back.worst.toFixed(0)} ms`);
      Object.assign(back, { n: 0, f: 0, js: 0, worst: 0, next: back.next + 2000 });
      if (since > 30000) back = null;
    }
  }
  if (ch) console.info(`graphics: rung ${ch.from} -> ${ch.to} (${ch.why}, ${gfx.fps.toFixed(0)} fps)`);
  // Less detail did not make it faster: something outside the game holds the frame rate, most often a
  // battery saver (Chrome's Energy Saver and the phones' low power modes give 30). Say so once: a player
  // sees only that the game is not smooth (Martin's MacBook on a low battery, 20 Nov).
  if (ch?.why === 'no gain' && gfx.capped && gfx.capped < 50 && !capTold) {
    capTold = true;
    stats.trouble('cap');
    if (mode === 'drive') hud.toast(isTouch ? `YOUR PHONE HOLDS THE GAME AT ${Math.round(gfx.capped)} FPS · LOW POWER MODE?` : `YOUR BROWSER HOLDS THE GAME AT ${Math.round(gfx.capped)} FPS · BATTERY SAVER? PLUG IN THE CHARGER`, 7000);
  }
  if (!optEl.classList.contains('hidden')) showGfx();
  if (buildHere) built = true;
  else { lastFrame.build = owed.ms; lastFrame.bwhat = owed.what; builtMs = 0; lastFrame.all = frameJs = performance.now() - t0; lastFrame.js = frameJs + owed.ms; buildAfter.ask(); }
}

// debug / test hook: the whole of it only for the automated tests and on a developer's own machine. On the live
// site the console gets the hitch account alone (26 Nov 2026: with the car in reach, `__game.car.spec` was one
// line to a car with twice the pull and grip, and two Audi 200 lap records were driven that way. The server now
// judges a record's drive against the car, src/race/plausible.js: this only takes the easy way in away.)
const devHook = navigator.webdriver || /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
window.__game = !devHook ? { hitches, card: cardFrames, cardTrust, hold, pace: steadyPace, dynres, spotSharp, cool, weigh } : (function testHook() { return {   // (a function's own list, not this file's body's: it was an eighth of that, and 58 KB is the most a function may have)
  newSky, north, lastFrame, alive: () => alive,
  halls: () => (driveIns || malls)?.info(),
  hmlParts: () => (hmlParts || tartuParts)?.info(), rigaParts: () => rigaParts?.info(), rigaOld: () => rigaOld?.info(), rigaTimber: () => rigaTimber?.info(), rigaPetals: () => rigaPetals?.info(), greens: () => prnGreens?.info(), yards: () => prnYards?.info(),
  walks: () => (hmlKerbs || tartuKerbs)?.info(),
  tapaRails: () => tapaRails?.info(),
  nature: () => nature, hmlKerbs: () => hmlKerbs?.info(), ahv: () => hmlTrack, thunder: () => thunder?.info(), bik: () => bikernieki?.info(), bikPlace: () => bikernieki, bikGate: () => bikGate?.info(), between: () => between?.info(), rxHalo: () => bikRxHalo, bikDriftHalo: () => bikDriftHalo, speedHalo: () => speedHalo, speedway: () => speedway?.info(), speedLap: () => speedLap, helMetro: () => helMetro?.info(), skywheel: () => skywheel, helRails: () => helRails?.info(), railLines: () => railLines, helStations: () => helStations?.info(), helQuays: () => helQuays?.info(), helTunnels: () => helTunnels,
  drone: () => drone, input, portal: () => portal, rays: () => sunRays, ways: () => ways,
  hitches, card: cardFrames, cardTrust, hold, pace: steadyPace, dynres, spotSharp, cool, weigh, quiet, weighStart, weighList, holdTo, rattleAt, rattleInfo, occlusion,
  // advance the physics without rendering (used by automated tests)
  sim(seconds, inp = {}) { for (let t = 0; t < seconds; t += 1 / 60) stepCar(car, inp, around(car), 1 / 60); },
  // (tools/toome-parity.mjs: the drive's own physics and what the car bumps into and knocks over in Tartu, a tick at a
  // time and nothing else, so a page with the Toomemägi remaster and one without can be driven the same and compared)
  step(inp = {}, n = 1) { for (let i = 0; i < n; i++) { stepCar(car, inp, around(car), 1 / 60); trackside.collide(car); props.update(car, 1 / 60); updateShelters(car, 1 / 60, audio); if (orident.info()) orident.update(car, 1 / 60, audio); if (sireli.tick) sireli.tick(car, 1 / 60, audio); updateFences(car, 1 / 60, audio); } },
  roadWear: () => roadWear,
  temporal, wetMirror, wetStreaks, rainbow, lampLight, carLights, worldLamps, streetAir, ambience, drawScene, ownLight: () => ownLight, placeLook, lookGet, lookPut, lookOpt, clouds: () => cloudPass && { cover: (() => { const t = cloudPass.target, hf = t.texture.type === THREE.HalfFloatType, px = hf ? new Uint16Array(t.width * t.height * 4) : new Uint8Array(t.width * t.height * 4); renderer.readRenderTargetPixels(t, 0, 0, t.width, t.height, px); let a = 0, m = 0; for (let i = 3; i < px.length; i += 4) { const v = hf ? THREE.DataUtils.fromHalfFloat(px[i]) * 255 : px[i]; a += v; m = Math.max(m, v); } return [a / (px.length / 4) / 255, m / 255]; })(), on: cloudPass.on, ready: !!cloudPass.material.uniforms.tNoise.value, z: LOW_AT.z, col: { ...LOW_COL }, fog: scene.fog.color.toArray(), sun: lights.sun.intensity, hemi: lights.hemi?.intensity, amb: lights.ambient?.intensity, low: { ...LOW }, at: { ...LOW_AT } }, aheadStart: () => aheadStart, lapAhead, cardLeft: () => cardQueue.length, splash: () => plunges, carwet: () => carWet, get car() { return car; }, get dragShot() { return dragRp?.view.shot ?? null; }, dragData: () => dragRp && { t0: dragRp.t0, a: dragRp.r.a, b: dragRp.r.b, specA: dragRp.specA.id, specB: dragRp.specB?.id }, dragCheck: () => dragRp && dragCheck(dragRp.r.a, dragRp.r.b, dragRp.t0, dragRp.specA, dragRp.specB, (x, z) => world.heightAt(x, z), camera.aspect), get velo() { return velo; }, get rx() { return rx; }, rxPlace: () => rxPlace, goRx, audruBack, audruPart, get tyres() { return tyres; }, get spots() { return SPOTS; }, get ermJump() { return ermJump; }, get towerLap() { return towerLap; }, get erm() { return erm; }, get camera() { return camera; }, get model() { return model; }, get world() { return world; }, jobs, warmer, speedCut, tex: () => shrinker?.stats, texList: () => shrinker?.list(), get lite() { return liteWhy; }, xlow, lag, get still() { return still; }, get warm() { return warm; }, get mode() { return mode; }, get flying() { return !!flyIn; }, setCar, goHome, goDrag, place, startDriving, watchReplay, openMap, dropAt, mapSpots: () => SPOTS, busyWhat, boardTrack, timedOn, skids: () => skids, smoke: () => smoke, bigmap: () => bigmap, renderer, scene, camera, gfx, gpu, terrain: () => terrain, photos: () => photos,
  groupCull: () => groupCull, skins: () => skinLog, tapaCross: () => tapaCross, thunderPlace: () => thunder, raketti: () => raketti, stadiumTower: () => stadiumTower, vantaa: () => vantaa, vanamoisa: () => vanamoisa, remaster: () => remaster, laululava: () => laululava, audruFar: () => audruFar, pave: () => pave, fuel: () => fuel, stores: () => stores, pirita: () => pirita, pikakari: () => pikakari, kadaka: () => kadaka, tartuMntSide: () => tartuMntSide, tartuPronksi: () => tartuPronksi, peetriRow: () => peetriRow, laagri: () => laagri, toomeLine: () => toomeLine, centreMarks: () => centreMarks, cityWalls: () => cityWalls, raeplats: () => raeplats, gates: () => gates, toompea: () => toompea, castle: () => castle, kiek: () => kiek, toomkirik: () => toomkirik, margareeta: () => margareeta, kadriorg: () => kadriorg, kadripalace: () => kadripalace, kumu: () => kumu, lennusadam: () => lennusadam, patarei: () => patarei, iglupark: () => iglupark, noblessner: () => noblessner, marinas: () => marinas, noblessnerFronts: () => noblessnerFronts, velodroom: () => velodroom, lauluvaljak: () => lauluvaljak, vabaduse: () => vabaduse, teletorn: () => teletorn, piritaKlooster: () => piritaKlooster, linnahall: () => linnahall, rocca: () => rocca, oleviste: () => oleviste, niguliste: () => niguliste, peetriKopli: () => peetriKopli, laike: () => laike, airport: () => airport, fkKart: () => fkKart, roccaKeskus: () => roccaKeskus, ulemisteKeskus: () => ulemisteKeskus, haabersti: () => haabersti, kristiineKeskus: () => kristiineKeskus, linnahallPark: () => linnahallPark, linnahallGate: () => linnahallGate, linnahallAround: () => linnahallAround, vegtind: () => vegtind, ferries: () => ferries, estoniaPst: () => estoniaPst, ravala: () => ravala, kanga: () => kanga, liivalaia: () => liivalaia, piritaTee: () => piritaTee, nommeTurg: () => nommeTurg, selver: () => selver, peetriSouth: () => peetriSouth, peetriEast: () => peetriEast, peetriNorth: () => peetriNorth, peetriSelver: () => peetriSelver, fahle: () => fahle, sikupilli: () => sikupilli, jarvevana: () => jarvevana, kopliLiinid: () => kopliLiinid, ulemisteT1: () => ulemisteT1, race: () => race, driftRuns: () => driftRuns, goDrift, audru: () => audruPlace, audruEntry: () => prnEntry, audruPaddock: () => prnPaddock, raceMode: () => raceMode, mp: () => mp, lastFrame, lane: () => lane, watch: () => watch, audio, props: () => props, janese: () => janese, parked: () => parked, busStops: () => busStops, orident: () => orident, aksi: () => aksi, karkna: () => karkna, discgolf: () => discgolf, elva: () => elva, propThin: () => propThin, pads, setup, get ctl() { return ctl; }, board: () => board, pirita: () => pirita, stage: () => stage, drag: () => drag, dragHist: () => dragHist, kudos: () => kudos, recNote, carLike: () => carLike, sideCam, get camView() { return camView; }, carCams, haze, look, reflect, waterMirror, shadowCache, sunBox, rplGreen: () => rplGreen, rplKart: () => rplKart, rplSm: () => rplSm, trackWoods: () => trackWoods, piritaWoods: () => trackWoods }; })();

boot().then(() => { warmer.countLights(); requestAnimationFrame(frame); }).catch((err) => {
  console.error(err);
  // (also when it stops after the garage was called up: __loadFail left such a page alone, and the copy of the garage come from stood at LOADING for
  // good, no frame ever drawn behind it; Martin, 30 Dec 2026: "clicked drive and it stopped loading at this point")
  window.__gameUp = false;
  $('#loadmsg').textContent = `Could not load the game: ${err.message}`;
  window.__loadFail?.(`Could not load the game: ${err.message}`);      // (and the copy of the page left, if any, goes)
});
