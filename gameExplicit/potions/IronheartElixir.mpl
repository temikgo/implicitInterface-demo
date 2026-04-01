"String"    use
"control"   use
"interface" use

"interfaces/Potion" use

IronheartElixir: @Potion [{
  id: String;
  name: String;
  strength: Int32;

  apply: [];
  getId: [id storageAddress @id addressToReference];
  getName: [name storageAddress @name addressToReference];

  assign: [
    id0: name0: strength0:;;;
    id0 @id set
    name0 @name set
    strength0 @strength set
  ];

  to: [IronheartElixir [.assign] keep];
}] implement;
