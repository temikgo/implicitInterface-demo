"Array"     use
"Owner"     use
"String"    use
"control"   use
"interface" use

"interfaces/Mob"    use
"interfaces/Potion" use

Goblin: @Mob [{
  name: String;
  maxHp: Int32;
  currentHp: Int32;
  attackPower: Int32;
  fled: Cond;
  loot: Potion Owner Array;

  getDamage: [attackPower attackPower 2 / +];
  takeDamage: [
    damage:;
    0 currentHp damage - max @currentHp set
    currentHp 0 > [currentHp maxHp 3 * 10 / <] && [TRUE !fled] when
  ];
  isAlive: [currentHp 0 > [fled ~] &&];
  getHp: [currentHp new];
  getAttack: [attackPower new];
  getName: [name storageAddress @name addressToReference];
  dropLoot: [
    fled [
      Potion Owner Array Ref
    ] [
      loot storageAddress @loot addressToReference
    ] if
  ];

  assign: [
    name0: maxHp0: attackPower0: loot0:;;;;
    name0 @name set
    maxHp0 @maxHp set
    maxHp0 @currentHp set
    attackPower0 @attackPower set
    @loot0 @loot set
  ];

  to: [Goblin [.assign] keep];
}] implement;
