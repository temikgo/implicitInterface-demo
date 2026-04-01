"Array"     use
"Owner"     use
"String"    use
"algorithm" use
"control"   use

"interfaces/Mob"    use
"interfaces/Potion" use
"mobs"              use
"potions"           use

Room: [{
  id: String;
  cleared: Cond;
  mobs: Mob Owner Array;
  potions: Potion Owner Array;

  serialize: [
    serializedMobs: String;
    mobs [.get .getName @serializedMobs.cat " " @serializedMobs.cat] each
    serializedPotions: String;
    potions [.get .getName @serializedPotions.cat " " @serializedPotions.cat] each
    (
      "Room #" id
      "[" cleared ["V"] ["X"] if "]\n"
      "Mobs:[ " serializedMobs "]\n"
      "Potions:[ " serializedPotions "]\n"
    ) assembleString
  ];

  assign: [
    id0: mobs0: potions0:;;;
    id0 @id set
    @mobs0 @mobs set
    @potions0 @potions set
  ];

  to: [Room [.assign] keep];
}];

globalRoomId: 0;

generateRoomsRandom: [
  random:;

  rooms: Room Array;
  4 @random.geti32 [
    mobs: @random generateMobsRandom;
    potions: @random generatePotionsRandom;

    globalRoomId 1 + !globalRoomId
    ("Room_" globalRoomId) assembleString @mobs @potions Room.to @rooms.append
  ] times

  @rooms
];

generateRooms: [
  virtual BENCH_R: 0;

  rooms: Room Array;
  BENCH_R [
    mobs: generateMobs;
    potions: generatePotions;

    globalRoomId 1 + !globalRoomId
    ("Room_" globalRoomId) assembleString @mobs @potions Room.to @rooms.append
  ] times

  @rooms
];
