"HashTable" use
"Owner"     use
"String"    use
"control"   use

"interfaces/Potion" use

Hero: [{
  name: String;
  maxHp: Int32;
  currentHp: Int32;
  attackPower: Int32;
  shieldBlock: Int32;
  shieldDurability: Int32;
  inventory: String Potion Owner HashTable;

  takeDamage: [
    amount:;
    shieldDurability 0 > [
      0 amount shieldBlock - max !amount
      shieldDurability 1 - !blockReady
    ] when
    0 currentHp amount - max @currentHp set
  ];
  isAlive: [currentHp 0 >];
  pickUp: [
    potion:;
    potion.get.getId @potion @inventory.insert
  ];

  assign: [
    name0: maxHp0: attackPower0:;;;
    name0 @name set
    maxHp0 @maxHp set
    maxHp0 @currentHp set
    attackPower0 @attackPower set
  ];

  to: [Hero [.assign] keep];
}];
