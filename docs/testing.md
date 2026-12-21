# How far the routine names have been tested

The names in `config/names.txt` come from reading the code. They were then checked by running the USA version in
an emulator that records, for every routine, how often it runs, what it writes, and which sprite was on screen.

What was run: every level number (512) with random button presses, every sprite number placed next to the player,
the map, the title screen, the castle scenes, the ending, and each player state.

| Check | Result |
|---|---|
| Entry points that ran at least once | 1386 of 1508 |
| Routines named after a sprite that run when that sprite is present | 135 of 135 |
| Drawing and effect routines switched off one at a time, where the picture changed | 84 of 115 |

What this does and does not show:

- A routine that ran is reachable code. That alone does not prove its name.
- Writes were compared with names for about 300 routines (drawing, sound, speed, palette and so on). The mismatches
  were read again, and each was explained by the routine writing somewhere the check did not look, such as the
  effect tables or the screen upload buffer, or by having nothing to do in the runs. No name had to be changed.
- Where switching a drawing routine off changed nothing, the sprite was usually off screen, on the map, or needed a
  setup the test did not give it. Those names are neither confirmed nor contradicted.
- "Entry points" includes extra labels inside routines, so the total is higher than the number of routines in the README.
- The other versions were not run. Their names are carried over from matching code.

## Entry points that never ran

These names rest on reading alone. Names starting with `Dead_` have no caller, so they are not expected to run.

- `0080FD` UploadSamples
- `009250` SetupWindowHDMA
- `00974C` DivideBy10_L
- `009B1A` GameMode_09
- `009B80` RunSaveMenu_L
- `009B88` RunSaveMenu
- `009BA8` SaveMenuInput_L
- `009BB0` SaveMenuInput
- `00A249` Dead_FrameAdvance
- `00A274` Dead_ExitAsBeaten
- `00A529` UploadMapTilemapPart
- `00A594` LoadMapPalette_L
- `00C578` Dead_PowerupCycle
- `00CC86` Dead_FreeMovement
- `00CC9F` DebugMoveAxis
- `00EB42` PlayerJumpOffWallRun
- `00FA10` Dead_ClearAllSprites
- `00FB00` PickGoalItem
- `00FC23` Dead_YoshiFetch
- `00FC7A` SpawnYoshiAtLevelStart
- `00FCEC` ClearAllSprites
- `00FF07` MovePlayerWithLayer
- `018157` SpriteStatus_0C
- `0187C5` Dead_0187C5
- `01A5D3` HitOtherSpriteBlock
- `01C062` Dead_RaiseSprite
- `01C5AE` GetCape
- `01DA90` MovePlayerXByA
- `01DFD9` BonusGameCheckLines
- `01E281` BonusGameSpawn1Up
- `01EC50` SetYoshiPlayerOffset
- `01F295` YoshiSpitsFire
- `01F6CD` YoshiGetsWings
- `028150` ExplosionHitsSprite
- `0286BF` YoshiStomp
- `028BB9` Dead_MusicNotes
- `028BC0` SpawnMusicNote
- `028C0F` MinorSprite_0B
- `029356` SpawnCoinAboveBlock
- `0294C1` GroundShakeHitsSprites
- `029BE4` StompShakeAndSmoke
- `029BF5` SpawnStompSmoke
- `029C3E` ExtSprite_0F
- `029D9D` ExtSprite_09
- `029F61` ExtSprite_11
- `02B82E` PokeySpawnLooseSegment
- `02B9A4` Dead_ChangeBlock
- `02B9BD` TurnSpritesToCoins
- `02B9D9` TurnSpriteToCoin
- `02B9FE` Dead_02B9FE
- `02BB23` YoshiDrawWing
- `02C0CF` Dead_02C0CF
- `02C5BC` ChuckSplit
- `02C6B5` Dead_02C6B5
- `02D0EA` Dead_ReadBlockAhead
- `02D2C7` Dead_AimAtSprite
- `02E429` Dead_02E429
- `02E559` ScalePlatformMove
- `02EAF2` SpawnFeather
- `02FDBC` ClusterSprite_01
- `02FE75` Dead_02FE75
- `02FECD` Dead_ClusterOffscreen
- `02FF6C` ClusterSpriteGive1Up
- `03A3E2` BowserDrawSpark
- `03A61D` BowserDropBowlingBall
- `03A6AC` BowserHurtFrames
- `03A6C8` ClearOtherSprites
- `03A8D6` BowserSpawnMushroom
- `03AA6E` PeachDrawInClownCar
- `03AC63` BowserSpawnPeach
- `03AF59` BowserDrawPropeller
- `03B019` BowserThrowMechakoopas
- `03B020` SpawnMechakoopa
- `03B0F3` BowserHitByMechakoopa
- `03B853` Dead_03B853
- `03C000` RevolvingDoorChangeTile
- `03C023` BabyYoshiEats_L
- `03C02F` BabyYoshiEats
- `03C1CA` SpriteSlideOffSteepSlope
- `03D674` DrawPeachMessage
- `04824D` Dead_MapYoshiCycle
- `048415` ScrollMapAxis
- `048509` FindMapPosition
- `04853B` MapWarpPlayer
- `049138` Dead_StarWarpAnywhere
- `049A24` MapSwitchSubmap
- `049A93` SetSubmapCamera
- `049DD1` MapProcess_07
- `049E22` MapProcess_06
- `049E4C` MapProcess_09
- `049E52` MapProcess_0B
- `049E9B` Dead_HexToDecimal
- `04DAEF` MapProcess_0A
- `04ED83` ChangeMapLevelTile
- `04EEAA` QueueDestroyedCastle
- `04F290` MapSwitchBlockBurst
- `04F397` BurstBlockNextAxis
- `04F39C` BurstBlockMoveAxis
- `04F3E5` RunMapMenu
- `04F407` CloseMapWindow
- `04F60E` DrawLivesExchangeDigits
- `04F8CC` MapSprite_01
- `04F993` MapSpriteAccelerate
- `04F9B8` MapSprite_02
- `04FA7D` MapSprite_03SetTimer
- `04FAF1` MapSprite_04
- `04FE00` DrawMapSpriteShadow
- `04FE45` DrawMapShadowHalf
- `04FE4E` MapSpriteApplyHeight
- `04FED7` MapSpriteTouchesPlayer
- `04FEEF` MapSpritePlayerDistance
- `05B329` PlayCoinSound
- `05BD7B` Dead_ScrollSetup
- `05C1AE` Dead_ScrollRun
- `05DAEF` PickChocolateIsland2Room
- `0CAB13` RunSceneWindow_L
- `0DA656` ExtObject_42
- `0DB571` ExtObject_68
- `0DCEA6` ExtObject_70
- `0DE971` ExtObject_5F
- `0DEA3E` ExtObject_66
- `0DEC68` ExtObject_81

## Drawing and effect routines confirmed by switching them off

`BallAndChainDrawBall`, `BanzaiBillDraw`, `BoneDraw`, `BonusBlockDraw`, `BooDraw`, `BooDraw_L`, `BowlingBallDraw`, `BowserStatueDraw`, `BubbleDraw`, `CarrotLiftDraw`, `ChuckDraw`, `ChuckDrawBody`, `ChuckDrawHead`, `Cluster06Draw`, `DinoDraw`, `DolphinDraw`, `DrawFireball`, `DrawFlatPlatform`, `DrawFlyingKoopa`, `DrawGoombaWings`, `DrawKoopaWings`, `DrawPlatformByID`, `DrawSprite16x32UpsideDown`, `DrawSprite16x32_L`, `DrawSpriteTiles_L`, `DrawWing`, `DrawWingTile`, `DrawWingedGoomba`, `DrawWings`, `DryBonesDraw`, `DryBonesDraw_L`, `FallingPlatformDraw`, `FireworkDrawRocket`, `FireworkDrawSparks`, `FishboneDraw`, `FishinBooDraw`, `FlyingTurnBlocksDraw`, `GasBubbleDraw`, `GhostHouseExitDraw`, `GoalTapeDraw`, `GrinderDraw`, `GrowingPipeDraw`, `HammerBroPlatformDraw`, `LakituCloudDraw`, `LavaPlatformDraw`, `LineRopeDraw`, `MagicDraw`, `MechakoopaDraw`, `MechakoopaDrawKey`, `MechakoopaDraw_L`, `MegaMoleDraw`, `MovingCastleBlockDraw`, `MovingHoleDraw`, `PeachDrawFrame`, `PipeLakituDraw`, `PorcuPufferDraw`, `ReflectingFireballDraw`, `RexDraw`, `RotatingPlatformDraw`, `ScalePlatformDraw`, `SpawnRandomSparkle`, `SpawnShooterSmoke`, `SpawnSmokeAtBlock`, `SpawnSparkle`, `SpawnSparkleEveryFourFrames`, `SpotlightDrawMarker`, `SumoBroDraw`, `SuperKoopaDraw`, `ThwompDraw`, `TimedLiftDraw`, `TorpedoTedDraw`, `TorpedoTedSmoke`, `TurnBlockBridgeDraw`, `UrchinDraw`, `VolcanoLotusDraw`, `WallFollowerDraw`, `WallSpringboardDraw`, `WoodenSpikeDraw`, `YoshiDraw`, `YoshiDrawBody`, `YoshiHouseBirdDraw`, `YoshiHouseSmokeDraw`, `YoshiHouseSmokeMain`, `YoshiHouseSmoke_L`
