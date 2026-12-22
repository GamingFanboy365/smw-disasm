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
- The other versions were run later; see [below](#the-other-versions).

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

The last 103 tables needed a closer look. For those we stopped at the exact moment of the read, replayed it with and without the change, and
compared video memory, colours and hardware registers as well as RAM.

Level objects got a test of their own, because the first rule only checked that some block changed. Every byte of a table was
replaced by its own position in the table, the object was built, and the blocks that appeared showed which entry goes where.

The other names that had only been compared by reading were then read a second time next to the code that uses each table.
Doubtful ones were checked in the emulator.

| Result | Tables |
|---|---|
| The change showed up where the name says, checked by a rule (an "XSpeeds" table changes an X speed) | 793 |
| Level object tables, each entry traced to the block it draws | 134 |
| Something changed, and the name was compared with it and with the code by reading | 812 |
| Named `Unused_`, and never read except after the game had crashed | 28 |

The first two rounds corrected 25 table names and two routines. The second reading corrected the names in the lower part of this
list, from the pipe on, with one more routine:

| Old name | New name | What the test showed |
|---|---|---|
| `FireworkSparksX2` | `FireworkSparksY` | It moves the sparks up and down, not sideways |
| `LightningX`, `LightningY`, `MapLightningTimes` | `MapCloudX`, `MapCloudY`, `MapCloudHeights` | They place the clouds that drift over the main map; the times were heights |
| `HammerTiles`, `HammerAttributes`, `HammerDraw` | `ReznorFireballTiles`, `ReznorFireballAttributes`, `ReznorFireballDraw` | Only read in Reznor's room, for his fireballs |
| `BoneTiles`, `BoneAttributes`, `BoneDraw` | `HammerBoneTiles`, `HammerBoneAttributes`, `HammerBoneDraw` | Shared by the Hammer Brother's hammer and the Dry Bones' bone |
| `ParachuteLandingTiles`, `MontyMoleTiles` | `ParachuteLandingFlips`, `MontyMoleFlips` | They choose how the four tiles are flipped, not which tiles |
| `EdgeRowTilesLeft`, `Middle`, `Right` and the same with `2` | `MidwayGateTilesTop`, `Middle`, `Bottom`; `GoalGateTilesTop`, `Middle`, `Bottom` | Each table is a row, not a column. Object `$15` draws the posts of the midway and goal gates; the second look is in exactly the 66 levels that have a goal tape |
| `YoshiSpitXSpeeds`, `YoshiSpitXOffsets`, `YoshiSpitXOffsetsHigh` | `YoshiLayEggXSpeeds`, `YoshiLayEggXOffsets`, `YoshiLayEggXOffsetsHigh` | They place and throw the egg Yoshi lays |
| `PaletteQueueSources`, `PaletteQueueOffsetsLow`, `PaletteQueueOffsetsHigh` | `PaletteQueueBanks`, `PaletteQueueAddressLow`, `PaletteQueueAddressHigh` | Three parts of 24-bit addresses |
| `MapPlayerDirectionBits` | `MapYoshiPaletteBits` | It changes Yoshi's palette on the map |
| `MapSkippedLevels` | `MapMusicRestartLevels` | It only decides whether the map music is started |
| `BonusBlockStartX` | the last byte of `LineJoinXSpeeds` | Bonus blocks use its address, but count from 1 |
| `Obj10_UpperTiles`, `Obj10_LowerTiles` | `Obj10_MouthTiles`, `Obj10_BodyTiles` | One holds the open end of a sideways pipe, the other the rest |
| `Obj34Set0_BodyTiles`, `Obj34Set0_EndTiles` | `Obj34Set0_TopTiles`, `Obj34Set0_LowerTiles` | The first is only the top block |
| `Obj37Set0_UpperTiles`, `Obj37Set0_BottomTiles` | `Obj37Set0_OddRowTiles`, `Obj37Set0_EvenRowTiles` | The rows take turns |
| `ExtObject87_Tiles`, `ExtObject88_Tiles` | `Obj3CSet0_Tiles`, `Obj39Set0_Tiles` | Drawn by other objects than the ones they were named after |
| `GroundTopOverEdgeTiles`, `GroundCornerOverEdgeTiles` | `GroundTopOverTile0E`, `GroundCornerOverTile08` | Used where ground meets that block |
| `TilesetObjectSetOffsets` | `ExtObject71_PictureOffsets` | Picks one of four pictures for extended objects `$71` to `$74` |
| `CastleSceneScrollSpeeds`, `ScenePlayerWalkFrames`, `SceneWalkBobY`, routine `CastleScenePlayerWalk` | `SceneEggXOffsets`, `SceneEggCarriedY`, `SceneEggBobY`, `CastleSceneEgg` | They place the rescued egg, not the player |
| `CandleFlameStates` | `SumoFlameStates` | Belongs to the Sumo Brother's flame |
| `BubbleSpriteOffsets` | `BubbleFrameStarts` | Picks an animation step, not a place in the sprite buffer |
| `CastleSceneTo192F` | `CastleSceneBackdrops` | Picks the backdrop colour |
| `Sprite83Acceleration` | `FlyingBlockAcceleration` | Used with the flying block's speed limits |
| `PipeBossX1`, `PipeBossX2` and ten more like them | `LemmyX`, `WendyX` and so on | The two sets are the two bosses. Comments had called them states, or front and back |

Limits:

- The test shows what a value feeds and when. It does not check every word of a name or comment, such as the order of entries.
- Wrong names had passed each earlier round, so a few more may still be there. Level objects are the best tested; names
  compared by reading are the least certain.
- Limits, end points and masks often changed something nearby (a direction flag, a timer) rather than the value they limit. Those were
  accepted if the code explained it.
- Some set-ups were made by writing to memory, so "read" does not always mean normal play gets there.
- The tables were changed one at a time in the USA version only.

Two results from this last group are worth knowing:

- `SubmergedSlopeBlocks`, `ObjectBitMasks` and `EventFlagBit` are masks and lists, so they were checked by outcome: a sprite no longer counts
  as being in water, collected items come back, and events on the map go missing.
- `Dead_Cluster...`, `MusicNote...`, `DebugMoveSteps`, `ScrollDistances` and `ScrollAcceleration2` belong to code nothing calls. We ran that code
  by force; normal play never reads them.

Two tables had been cut short in the source, which made their ends look unused. Both were confirmed in the emulator:

- `BowserThrowAngle` has 64 entries, not 20. One full throw reads all of them, and the second half tilts the clown car the other way.
- The last byte of `ScrollPathY` is the end point of the camera path in level `0C8`. It is read all through the last stretch.

## Where tables start and end

Every recorded read was matched to the instruction that made it, and then to the table the byte belongs to. A reader that runs from one table
into the next points to a boundary in the wrong place, unless the test itself had set an impossible index. 17 places in the source were wrong:

- **Index from 1 or 2.** The code names an address before the table, so the first bytes had been given to the wrong table: `PlayerCollisionPointsX`
  and `Y`, the four `ExtSpriteHitbox` tables, `BounceBlockTiles`, `YoshiColourOrder`, `PlayerPriorityBits`, `ChuckHurtTimes`, `SteerXSpeedLimits`,
  `SpriteWallPush`, `ScorePopupAttributes`, `MoppingPlayerXTargets`, `TileAnimSwitch` and `BossRoomType`.
- **Records split up.** `MapSpriteStart` is 13 entries of five bytes, and the start positions of map sprite `0A` come after it. `Layer2LoopRanges`
  and `Layer2UpDownRanges` hold pairs that had been listed as two tables. `MapSpriteSwingLimits` has ten entries.
- **Code taken for data.** `Dead_EraseBossFireball` was the end of `BossFireballOAMOffsets`.

The recordings cover both ends of most tables; 410 miss one or both. For 234 of those, code or a neighbouring table that is read from its own first
byte settles the edges. The other 176 were checked by reading the code, which found five more:

- `LineJoinXSpeeds` has 64 entries, like `LineJoinYSpeeds`. Its last byte had been listed as unused.
- The six `QuakeHitbox` tables are read from index 1, so every value had been one place off.
- `MapSprite06FrameMasks` and `MapSprite06Stops` are also read from index 1, and `MapSprite06YHigh` has three entries.
- `CastleSceneBackdrops`, `CastleSceneBackgroundPalettes` and `CastleSceneStripes` start one byte later. Scenes count from 1, and the credits are
  number 8.
- `ChuckArmOffsets` was two tables: `ChuckArmXOffsets` and `ChuckArmYOffsets`.

These 176 rest on reading, not on a recording of every byte.

## The other versions

The names in the Japanese, European, arcade and prototype versions are mostly carried over from the USA version by matching code. To check them, one
script was run on all six: every level number with the same random button presses, every sprite number, the map, the title screen, the castle
scenes, the ending and each player state. What each routine wrote and which code read each table were then compared with the USA version.

| | J | E0 | E1 | SS | B |
|---|---|---|---|---|---|
| Routines that ran here and in the USA version | 1338 | 1335 | 1334 | 1336 | 1340 |
| ... and wrote to the same variables | 1298 | 1279 | 1258 | 1301 | 1314 |
| Tables read in both, always by the same code | 1452 | 1450 | 1446 | 1449 | 1451 |

The 26-76 routines per version that wrote elsewhere were looked over as a list, not traced one by one. Most are run by an interrupt or run other
routines, act on whatever the random play met, or are known to differ between versions. None pointed to a wrong name.
The two digital re-releases, which differ by three colours, were not run.

About 160 entry points per version did not run in this script. The hand-made set-ups used for the USA version were then run on the others, along with
more random play in the levels and with the sprites that had set each routine off before:

| | J | U | E0 | E1 | SS | B |
|---|---|---|---|---|---|---|
| Entry points | 1513 | 1514 | 1511 | 1511 | 1510 | 1516 |
| Ran | 1480 | 1481 | 1481 | 1481 | 1478 | 1486 |
| Never ran | 33 | 33 | 30 | 30 | 32 | 30 |

Those that never ran can only be reached from code that nothing calls, in every version. In the prototype that code is smaller: its power-up,
free-movement and map Yoshi controls work.

For the 90-103 newly run routines per version that could be compared, 87-101 wrote to the same variables as in the USA version. The rest were read:
one led to a real difference, the lists cleared after a Game Over (see [versions.md](versions.md)). None showed a wrong name.

Direct tests of the documented differences are marked **tested** in [versions.md](versions.md). The checks changed these:

- **Two jump tables had an entry too many.** `ClusterSpriteTable` has nine entries; in J and E1 the first two bytes of `Cluster07BobSteps` had
  been taken for a tenth, `ClusterSprite_09`. The table at `01D11D` has two; everywhere but in J a spare `RTS` and a speed had been taken for a third.
- **`WallWalkerXSpeeds`** had been called `TiltFloorSpeed`, and started a byte late. It holds the sideways speeds of Morton and Roy.
- **The arcade castle scenes** are paused by a held button. The notes had said that it hurried them.

All code and tables were later compared line by line (`tools/compare.py`), which found about 15 more differences, now in `versions.md`.

## Drawing and effect routines confirmed by switching them off

`BallAndChainDrawBall`, `BanzaiBillDraw`, `HammerBoneDraw`, `BonusBlockDraw`, `BooDraw`, `BooDraw_L`, `BowlingBallDraw`, `BowserStatueDraw`, `BubbleDraw`, `CarrotLiftDraw`, `ChuckDraw`, `ChuckDrawBody`, `ChuckDrawHead`, `Cluster06Draw`, `DinoDraw`, `DolphinDraw`, `DrawFireball`, `DrawFlatPlatform`, `DrawFlyingKoopa`, `DrawGoombaWings`, `DrawKoopaWings`, `DrawPlatformByID`, `DrawSprite16x32UpsideDown`, `DrawSprite16x32_L`, `DrawSpriteTiles_L`, `DrawWing`, `DrawWingTile`, `DrawWingedGoomba`, `DrawWings`, `DryBonesDraw`, `DryBonesDraw_L`, `FallingPlatformDraw`, `FireworkDrawRocket`, `FireworkDrawSparks`, `FishboneDraw`, `FishinBooDraw`, `FlyingTurnBlocksDraw`, `GasBubbleDraw`, `GhostHouseExitDraw`, `GoalTapeDraw`, `GrinderDraw`, `GrowingPipeDraw`, `HammerBroPlatformDraw`, `LakituCloudDraw`, `LavaPlatformDraw`, `LineRopeDraw`, `MagicDraw`, `MechakoopaDraw`, `MechakoopaDrawKey`, `MechakoopaDraw_L`, `MegaMoleDraw`, `MovingCastleBlockDraw`, `MovingHoleDraw`, `PeachDrawFrame`, `PipeLakituDraw`, `PorcuPufferDraw`, `ReflectingFireballDraw`, `RexDraw`, `RotatingPlatformDraw`, `ScalePlatformDraw`, `SpawnRandomSparkle`, `SpawnShooterSmoke`, `SpawnSmokeAtBlock`, `SpawnSparkle`, `SpawnSparkleEveryFourFrames`, `SpotlightDrawMarker`, `SumoBroDraw`, `SuperKoopaDraw`, `ThwompDraw`, `TimedLiftDraw`, `TorpedoTedDraw`, `TorpedoTedSmoke`, `TurnBlockBridgeDraw`, `UrchinDraw`, `VolcanoLotusDraw`, `WallFollowerDraw`, `WallSpringboardDraw`, `WoodenSpikeDraw`, `YoshiDraw`, `YoshiDrawBody`, `YoshiHouseBirdDraw`, `YoshiHouseSmokeDraw`, `YoshiHouseSmokeMain`, `YoshiHouseSmoke_L`
