"Array"   use
"Owner"   use
"String"  use
"control" use

"interfaces/Potion"       use
"potions/BarrierBrew"     use
"potions/HealingPotion"   use
"potions/IronheartElixir" use

globalPotionId: 0;

generatePotionsRandom: [
  random:;

  potions: Potion Owner Array;
  3 @random.geti32 0 = [
    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "barrier_brew" toString
    3 @random.geti32 1 +
    BarrierBrew.to owner .lower @potions.append
  ] when
  2 @random.geti32 0 = [
    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "healing_potion" toString
    10 @random.geti32 1 +
    HealingPotion.to owner .lower @potions.append
  ] when
  10 @random.geti32 0 = [
    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "ironheart_elixir" toString
    2 @random.geti32 1 +
    IronheartElixir.to owner .lower @potions.append
  ] when

  @potions
];

generatePotions: [
  virtual BENCH_P: 0;

  potions: Potion Owner Array;
  BENCH_P [
    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "barrier_brew" toString
    2
    BarrierBrew.to owner .lower @potions.append

    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "healing_potion" toString
    5
    HealingPotion.to owner .lower @potions.append

    globalPotionId 1 + !globalPotionId
    ("Potion_" globalPotionId) assembleString
    "ironheart_elixir" toString
    1
    IronheartElixir.to owner .lower @potions.append
  ] times

  @potions
];
