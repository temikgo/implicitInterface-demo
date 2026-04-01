"Array"             use
"String"            use
"control"           use
"implicitInterface" use

"interfaces/Potion" use

Mob: [{
  getDamage: {
    out: Int32;
  };
  takeDamage: {
    damage: Int32;
    out: ();
  };
  isAlive: {
    out: Cond;
  };
  getHp: {
    out: Int32;
  };
  getAttack: {
    out: Int32;
  };
  getName: {
    out: String Ref;
  };
  dropLoot: {
    out: Potion Array Ref;
  };
}] implicitInterface;
