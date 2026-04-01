"String"  use
"control" use

"Dungeon" use
"Hero"    use
"Room"    use

() 0 () [
  hero: "Pudge" toString 123456789 10 Hero.to;
  dungeon: "Dungeon_1" toString @hero generateRooms Dungeon.to;
  @dungeon.run
  0
] "main" exportFunction
