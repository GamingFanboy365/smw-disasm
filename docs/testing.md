# How far the names have been tested

The names in `config/names.txt` come from reading the code. They were then checked by running the USA version in
an emulator that records, for every routine, how often it runs, what it writes, and which sprite was on screen.

What was run: every level number (512) with random button presses, every sprite number placed next to the player,
the map, the title screen, the castle scenes, the ending, and each player state.

| Check | Result |
|---|---|
| Entry points that ran in the broad runs described above | 1386 of 1508 |
| Entry points that ran after setting up memory by hand | 96 more |
| Never ran | 31, all of them only reachable from code that nothing calls (five were found after the runs) |
| Routines named after a sprite that run when that sprite is present | 135 of 135 |
| Drawing and effect routines switched off one at a time, where the picture changed | 84 of 115 |

What this does and does not show:

- A routine that ran is reachable code. That alone does not prove its name.
- Writes were compared with names for about 300 routines (drawing, sound, speed, palette and so on). The mismatches
  were read again, and each was explained by the routine writing somewhere the check did not look, such as the
  effect tables or the screen upload buffer, or by having nothing to do in the runs. No name had to be changed.
- Where switching a drawing routine off changed nothing, the sprite was usually off screen, on the map, or needed a
  setup the test did not give it. Those names are neither confirmed nor contradicted.
- The routines run by hand-made set-ups were triggered by writing to memory (a boss's phase, a menu number, a carried
  item), or by editing a level in memory. That shows what the routine does, not that normal play reaches it. What each
  one wrote was compared with its name, and none contradicted it.
- "Entry points" includes extra labels inside routines, so the total is higher than the number of routines in the README.
- The other versions were not run. Their names are carried over from matching code.

## Entry points that never ran

These names rest on reading alone.

Only reachable from code that nothing calls:

- `00A249` Dead_FrameAdvance
- `00A274` Dead_ExitAsBeaten
- `00C578` Dead_PowerupCycle
- `00CC86` Dead_FreeMovement
- `00CC9F` DebugMoveAxis
- `00FA10` Dead_ClearAllSprites
- `00FC23` Dead_YoshiFetch
- `0187C5` Dead_0187C5
- `01C062` Dead_RaiseSprite
- `028BB9` Dead_MusicNotes
- `028BC0` SpawnMusicNote
- `02B9A4` Dead_ChangeBlock
- `02B9FE` Dead_02B9FE
- `02C0CF` Dead_02C0CF
- `02C6B5` Dead_02C6B5
- `02D0EA` Dead_ReadBlockAhead
- `02D2C7` Dead_AimAtSprite
- `02E429` Dead_02E429
- `02FE75` Dead_02FE75
- `02FECD` Dead_ClusterOffscreen
- `03B853` Dead_03B853
- `04824D` Dead_MapYoshiCycle
- `049138` Dead_StarWarpAnywhere
- `049E9B` Dead_HexToDecimal
- `05BD7B` Dead_ScrollSetup
- `05C1AE` Dead_ScrollRun
- `00D27C` Dead_FollowPipeY
- `01DF49` Dead_BonusBlockAnimate
- `02AF29` Dead_RemoveScorePopup
- `02CE8C` Dead_WallSpringboardDraw
- `03B857` Dead_DespawnOffscreenRange2

## Entry points that ran only after a hand-made set-up

`UploadSamples`, `SetupWindowHDMA`, `DivideBy10_L`, `GameMode_09`, `RunSaveMenu_L`, `RunSaveMenu`, `SaveMenuInput_L`, `SaveMenuInput`, `UploadMapTilemapPart`, `LoadMapPalette_L`, `PickGoalItem`, `SpawnYoshiAtLevelStart`, `ClearAllSprites`, `SpriteStatus_0C`, `HitOtherSpriteBlock`, `GetCape`, `MovePlayerXByA`, `BonusGameCheckLines`, `BonusGameSpawn1Up`, `SetYoshiPlayerOffset`, `YoshiSpitsFire`, `ExplosionHitsSprite`, `MinorSprite_0B`, `SpawnCoinAboveBlock`, `GroundShakeHitsSprites`, `ExtSprite_0F`, `ExtSprite_09`, `ExtSprite_11`, `TurnSpritesToCoins`, `TurnSpriteToCoin`, `YoshiDrawWing`, `ChuckSplit`, `ScalePlatformMove`, `SpawnFeather`, `ClusterSprite_01`, `ClusterSpriteGive1Up`, `BowserDrawSpark`, `BowserDropBowlingBall`, `BowserHurtFrames`, `BowserSpawnMushroom`, `PeachDrawInClownCar`, `BowserSpawnPeach`, `BowserDrawPropeller`, `BowserThrowMechakoopas`, `SpawnMechakoopa`, `BowserHitByMechakoopa`, `RevolvingDoorChangeTile`, `SpriteSlideOffSteepSlope`, `DrawPeachMessage`, `ScrollMapAxis`, `FindMapPosition`, `MapWarpPlayer`, `MapSwitchSubmap`, `SetSubmapCamera`, `MapProcess_07`, `MapProcess_06`, `MapProcess_09`, `MapProcess_0B`, `MapProcess_0A`, `QueueDestroyedCastle`, `MapSwitchBlockBurst`, `BurstBlockNextAxis`, `BurstBlockMoveAxis`, `RunMapMenu`, `CloseMapWindow`, `DrawLivesExchangeDigits`, `MapSprite_01`, `MapSpriteAccelerate`, `MapSprite_02`, `MapSprite_03SetTimer`, `MapSprite_04`, `DrawMapSpriteShadow`, `DrawMapShadowHalf`, `MapSpriteApplyHeight`, `MapSpriteTouchesPlayer`, `MapSpritePlayerDistance`, `PlayCoinSound`, `PickChocolateIsland2Room`, `RunSceneWindow_L`, `ExtObject_42`, `ExtObject_68`, `ExtObject_70`, `ExtObject_5F`, `ExtObject_66`, `ExtObject_81`

## The last entry points to run

These eleven needed exact conditions. Except where noted, the game's own code led to them once the situation was set up.

| Entry point | Situation | What happened |
|---|---|---|
| `00EB42` PlayerJumpOffWallRun | The player runs up a wall from a triangle block and touches an enemy | Thrown off the wall, and the power-up is lost |
| `00FF07` MovePlayerWithLayer | The player stands in the winged cage `$88` | Ran only after removing the instruction at `00EF68`; see below |
| `01F6CD` YoshiGetsWings | Yoshi touches a winged item (sprite `$7E` in state 1 or 2) | Yoshi gets wings; in state 2 the player also flies up |
| `0286BF` YoshiStomp, `029BE4` StompShakeAndSmoke, `029BF5` SpawnStompSmoke | Yoshi lands with a yellow shell in his mouth | The ground shakes and two puffs of smoke fly out |
| `02B82E` PokeySpawnLooseSegment | A fast shell hits Pokey | One segment comes loose. The shell's speed was held by hand |
| `03A6C8` ClearOtherSprites | The Big Boo Boss takes its third hit | The other enemy on screen turns into a puff of smoke |
| `03C023` BabyYoshiEats_L, `03C02F` BabyYoshiEats | Baby Yoshi touches a second thing while still eating the first | The first disappears at once; a mushroom makes him grow up |
| `04ED83` ChangeMapLevelTile | A map event that changes a level tile (phases 5 and 6 of `MapProcess_01`) | The tile changes on the map |

The winged cage sets `$18B5` when the player lands on its floor, and calls `MovePlayerWithLayer` if it is still set on the
next frame. The player's landing code at `00EF68` clears it first, so the call was never made in our runs. This may
be why the cage did not carry the player. The cage is not used in any level.

## Table names

The names in `config/data.txt` were tested in the USA version by changing them. Whenever the game first read a table, the
emulator went back a few frames, altered every byte of it, and played the same moment again with the same buttons. The first
frame on which memory differed shows what the table feeds: a sprite's X speed, a tile number, a colour, a level block. We
also noted which sprites were loaded whenever each table was read, so a table named after an enemy should be read
when that enemy is there.

What was run: all the runs described above, plus set-ups made by hand for tables that had not been read.

| Result | Tables |
|---|---|
| The change showed up where the name says, checked by a rule (an "XSpeeds" table changes an X speed) | 903 |
| Something changed, and the name was compared with it by reading | 734 |
| Read by the game, but no change that settles the name | 51 |
| Never read in any run | 52 |
| Named `Unused_`, and never read except after the game had crashed | 27 |

Ten table names were wrong and have been corrected, with two routines:

| Old name | New name | What the test showed |
|---|---|---|
| `FireworkSparksX2` | `FireworkSparksY` | It moves the sparks up and down, not sideways |
| `LightningX`, `LightningY`, `MapLightningTimes` | `MapCloudX`, `MapCloudY`, `MapCloudHeights` | They place the clouds that drift over the main map; the times were heights |
| `HammerTiles`, `HammerAttributes`, `HammerDraw` | `ReznorFireballTiles`, `ReznorFireballAttributes`, `ReznorFireballDraw` | Only read in Reznor's room, for his fireballs |
| `BoneTiles`, `BoneAttributes`, `BoneDraw` | `HammerBoneTiles`, `HammerBoneAttributes`, `HammerBoneDraw` | Shared by the Hammer Brother's hammer and the Dry Bones' bone |
| `ParachuteLandingTiles`, `MontyMoleTiles` | `ParachuteLandingFlips`, `MontyMoleFlips` | They choose how the four tiles are flipped, not which tiles |

Limits:

- The test shows what a value feeds and when. It does not check every word of a name or comment, such as the order of entries.
- Limits, end points and masks often changed something nearby (a direction flag, a timer) rather than the value they limit. Those were
  accepted if the code explained it.
- Some set-ups were made by writing to memory, so "read" does not always mean normal play gets there.
- The other versions were not run.

Read, but not settled: `BackdropChannelBits`, `BowserHoverXSpeedLimits`, `BowserSwingXSpeedLimits`, `CastleLevels`,
`ConveyorSpriteXSteps`, `ConveyorSpriteXStepsHigh`, `DespawnYLimits_Bank3`, `DinoFlameHeights`,
`DinoFlameXOffsetsHigh`, `DinoFlameYOffsets`, `DinoFlameYOffsetsHigh`, `EdgeRowTilesRight2`, `EventFlagBit`,
`FishinBooFlameXOffsets`, `FlashingColours`, `GoalItemSameAsReserve`, `HammerPlatformHitYOffsets`,
`KeyholeWindowMasks`, `KeyholeWindowTargets`, `LRScrollTargets`, `Layer3TideTurnPoints`, `LevelGraphicsVRAM`,
`MapCameraMax`, `MapEventTile`, `MapMenuWindowTargets`, `MapScriptedLevels`, `MapScrollLimit`, `MapSkippedLevels`,
`MapTilemapPartSource`, `MapTilemapPartVRAM`, `Mode7BlockTiles`, `Mode7BossMap`, `Mode7BossTileAddresses`,
`NetKoopaTurnMasks`, `ObjectBitMasks`, `PaletteQueueSources`, `PlayerPalettes`, `PlayerSlowdown2`, `SavePromptTiles`,
`ScrollPathDivisors`, `SpecialSprite2`, `SpotlightTurnPoints`, `SpriteGraphicsVRAM`, `SpriteSlotEnd`,
`SpriteSlotEndSpecial1`, `StarRoadWarpY`, `SubmergedSlopeBlocks`, `SumoFlameHitboxY`, `SwitchLayerYTargets`,
`VerticalScrollLines`, `WindowHdmaSettings`.

Never read: `BonusBlockStartX`, `BowserBounceXSpeeds`, `CastNameAddresses`, `CastleRuinTile`,
`CreatingBlockPathEarly`, `Dead_ClusterXLimits`, `Dead_ClusterXLimitsHigh`, `Dead_ClusterYLimits`,
`Dead_ClusterYLimitsHigh`, `DebugMoveSteps`, `DestroyableCastleTiles`, `DestroyedCastleTilesBottom`,
`DestroyedCastleTilesTop`, `DismountYoshiXSpeeds`, `MapDirectionIndex`, `MapPlayerDirectionBits`,
`MapPlayerTiles_Yoshi`, `MapPlayerX_Yoshi`, `MapPlayerY_Yoshi`, `MapSprite06Bits`, `MapSprite06FrameMasks`,
`MapSprite06Stops`, `MapSprite06X`, `MapSprite06XHigh`, `MapSprite06Y`, `MapSprite06YHigh`, `MapSwapX`, `MapSwapY`,
`MontyMoleChaseXSpeedLimits`, `MusicNoteXOffsets`, `MusicNoteXOffsetsHigh`, `MusicNoteXSpeeds`, `NetDoorSlowSpeeds`,
`Obj36Set2_Tiles`, `PipeBossDecoyHitFrames`, `PipeEntranceTimers`, `PlayerEntranceYOffsets`, `PowerupSpriteIDs`,
`ScrollAcceleration2`, `ScrollAcceleration4`, `ScrollDistances`, `StompSmokeXOffsets`, `StompSmokeXOffsetsHigh`,
`StompSmokeXSpeeds`, `SurfaceFishJumpSpeeds`, `Text_CastAfterFunky`, `WigglerStompSounds`, `YoshiRunAwaySpeeds`,
`YoshiSpitXOffsets`, `YoshiSpitXOffsetsHigh`, `YoshiSpitXSpeeds`, `YoshiSwallowFrames`.

## Drawing and effect routines confirmed by switching them off

`BallAndChainDrawBall`, `BanzaiBillDraw`, `HammerBoneDraw`, `BonusBlockDraw`, `BooDraw`, `BooDraw_L`, `BowlingBallDraw`, `BowserStatueDraw`, `BubbleDraw`, `CarrotLiftDraw`, `ChuckDraw`, `ChuckDrawBody`, `ChuckDrawHead`, `Cluster06Draw`, `DinoDraw`, `DolphinDraw`, `DrawFireball`, `DrawFlatPlatform`, `DrawFlyingKoopa`, `DrawGoombaWings`, `DrawKoopaWings`, `DrawPlatformByID`, `DrawSprite16x32UpsideDown`, `DrawSprite16x32_L`, `DrawSpriteTiles_L`, `DrawWing`, `DrawWingTile`, `DrawWingedGoomba`, `DrawWings`, `DryBonesDraw`, `DryBonesDraw_L`, `FallingPlatformDraw`, `FireworkDrawRocket`, `FireworkDrawSparks`, `FishboneDraw`, `FishinBooDraw`, `FlyingTurnBlocksDraw`, `GasBubbleDraw`, `GhostHouseExitDraw`, `GoalTapeDraw`, `GrinderDraw`, `GrowingPipeDraw`, `HammerBroPlatformDraw`, `LakituCloudDraw`, `LavaPlatformDraw`, `LineRopeDraw`, `MagicDraw`, `MechakoopaDraw`, `MechakoopaDrawKey`, `MechakoopaDraw_L`, `MegaMoleDraw`, `MovingCastleBlockDraw`, `MovingHoleDraw`, `PeachDrawFrame`, `PipeLakituDraw`, `PorcuPufferDraw`, `ReflectingFireballDraw`, `RexDraw`, `RotatingPlatformDraw`, `ScalePlatformDraw`, `SpawnRandomSparkle`, `SpawnShooterSmoke`, `SpawnSmokeAtBlock`, `SpawnSparkle`, `SpawnSparkleEveryFourFrames`, `SpotlightDrawMarker`, `SumoBroDraw`, `SuperKoopaDraw`, `ThwompDraw`, `TimedLiftDraw`, `TorpedoTedDraw`, `TorpedoTedSmoke`, `TurnBlockBridgeDraw`, `UrchinDraw`, `VolcanoLotusDraw`, `WallFollowerDraw`, `WallSpringboardDraw`, `WoodenSpikeDraw`, `YoshiDraw`, `YoshiDrawBody`, `YoshiHouseBirdDraw`, `YoshiHouseSmokeDraw`, `YoshiHouseSmokeMain`, `YoshiHouseSmoke_L`
