"Array"     use
"Owner"     use
"String"    use
"control"   use
"interface" use

"interfaces/Mob"    use
"interfaces/Potion" use

Skeleton: @Mob [{
  name: String;
  maxHp: Int32;
  currentHp: Int32;
  attackPower: Int32;
  blockPower: Int32;
  blockReady: Cond;
  loot: Potion Owner Array;

  getDamage: [
    TRUE !blockReady
    attackPower new
  ];
  takeDamage: [
    damage:;
    blockReady [
      0 damage blockPower - max @damage set
      FALSE !blockReady
    ] when
    currentHp damage > [
      maxHp currentHp damage - 2 + min @currentHp set
    ] [
      0 @currentHp set
    ] if
    0 currentHp damage - max @currentHp set
  ];
  isAlive: [currentHp 0 >];
  getHp: [currentHp new];
  getAttack: [attackPower new];
  getName: [name storageAddress @name addressToReference];
  dropLoot: [loot storageAddress @loot addressToReference];

  assign: [
    name0: maxHp0: attackPower0: loot0:;;;;
    name0 @name set
    maxHp0 @maxHp set
    maxHp0 @currentHp set
    attackPower0 @attackPower set
    @loot0 @loot set
  ];

  to: [Skeleton [.assign] keep];
}] implement;
