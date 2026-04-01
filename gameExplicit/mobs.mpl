"Array"     use
"Owner"     use
"String"    use
"algorithm" use
"control"   use

"interfaces/Mob" use
"mobs/Dragon"    use
"mobs/Goblin"    use
"mobs/Skeleton"  use
"potions"        use

generateMobsRandom: [
  random:;

  mobs: Mob Owner Array;
  5 [
    roll: 100 @random.geti32;
    roll (
      [0 49 between] [
        "skeleton" toString
        8 @random.geti32 8 + #8-15 hp
        4 @random.geti32 3 + #3-6 atk
        @random generatePotionsRandom
        Skeleton.to owner .lower @mobs.append
      ]
      [50 74 between] [
        "goblin" toString
        11 @random.geti32 10 + #10-20 hp
        4 @random.geti32 3 + #3-6 atk
        @random generatePotionsRandom
        Goblin.to owner .lower @mobs.append
      ]
      [75 84 between] [
        "dragon" toString
        11 @random.geti32 20 + #20-30 hp
        3 @random.geti32 8 + #8-10 atk
        @random generatePotionsRandom
        Dragon.to owner .lower @mobs.append
      ]
      []
    ) cond
  ] times

  @mobs
];

generateMobs: [
  virtual BENCH_M: 0;

  mobs: Mob Owner Array;
  BENCH_M [
    "skeleton" toString 12 4 generatePotions
    Skeleton.to owner .lower @mobs.append

    "goblin" toString 15 4 generatePotions
    Goblin.to owner .lower @mobs.append

    "dragon" toString 25 9 generatePotions
    Dragon.to owner .lower @mobs.append
  ] times

  @mobs
];
