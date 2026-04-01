"Array"     use
"String"    use
"algorithm" use
"control"   use

"Hero" use
"Room" use

Dungeon: [{
  id: String;
  hero: Hero;
  rooms: Room Array;
  logs: String Array;

  printSnapshot: [
    ("Dungeon #" id "\n") printList
    rooms [.serialize print] each
  ];
  printLogs: [
    ("Dungeon #" id " logs:\n") printList
    logs [print "\n" print] each
  ];

  run: [
    (
      "Hero " hero.name
      " enters the dungeon #" id
      " (" hero.maxHp "hp " hero.attackPower "atk)"
    ) assembleString @logs.append
    @rooms [
      enterRoom
      hero.isAlive ~
    ] any [
      "Hero dies" toString @logs.append
    ] [
      ("Hero clears the dungeon #" toString id) assembleString @logs.append
    ] if
  ];

  enterRoom: [
    room:;
    ("Hero enters the room #" room.id) assembleString @logs.append
    @room.@mobs [
      mob:;
      @mob runCombat
      hero.isAlive [@mob.dropLoot storageAddress 0nx = ~] && [
        @mob.dropLoot [
          potion:;
          ("Hero loots " potion.getName) assembleString @logs.append
          @potion @hero.pickUp
        ] each
        @mob.dropLoot new drop
      ] when
      hero.isAlive ~
    ] any ~ [
      @room.@potions [
        potion:;
        ("Hero picks up " potion.getName) assembleString @logs.append
        @potion @hero.pickUp
      ] each
      @room.@potions new drop
      ("Hero clears the room #" room.id) assembleString @logs.append
      TRUE @room.!cleared
      hero.inventory [
        potion:;
        ("Hero applies potion " potion.value.getName " (" potion.key ")") assembleString @logs.append
        potion.value.apply
      ] each
      @hero.@inventory new drop
    ] when
  ];

  runCombat: [
    mob:;
    (
      "Hero " hero.name "(" hero.currentHp
      " hp) fights against " mob.getName
      " (" mob.getHp "hp " mob.getAttack "atk)"
    ) assembleString @logs.append
    round: 0;
    [hero.isAlive [mob.isAlive] &&] [
      round 1 + !round
      heroHpBefore: hero.currentHp new;
      mobHpBefore:  mob.getHp;
      heroDamage:   hero.attackPower new;
      mobDamage:    mob.getDamage;
      mobDamage @hero.takeDamage
      heroDamage @mob.takeDamage
      (
        "Round #" round ": "
        hero.name " " heroHpBefore "->" hero.currentHp " "
        mob.getName " " mobHpBefore "->" mob.getHp
      ) assembleString @logs.append
    ] while
  ];

  assign: [
    id0: hero0: rooms0:;;;
    id0 @id set
    @hero0 @hero set
    @rooms0 @rooms set
  ];

  to: [Dungeon [.assign] keep];
}];
