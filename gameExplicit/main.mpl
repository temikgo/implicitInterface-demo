"RandomLCG" use
"String"    use
"control"   use

"Dungeon" use
"Hero"    use
"Room"    use

() 0 () [
  random: RandomLCG;
  179n32 @random.!seed

  hero: "Serge" toString 100 10 Hero.to;
  dungeon: "Dungeon_1" toString @hero @random generateRoomsRandom Dungeon.to;

  dungeon.printSnapshot LF print
  @dungeon.run
  dungeon.printLogs LF print
  dungeon.printSnapshot
  0
] "main" exportFunction
