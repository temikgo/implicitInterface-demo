"Array"     use
"Owner"     use
"String"    use
"control"   use
"interface" use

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
    out: Potion Owner Array Ref;
  };
}] interface;
