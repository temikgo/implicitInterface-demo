"control"          use
"memory.mplFree"   use
"memory.mplMalloc" use

implicitInterface: [
  virtual methods: call dup virtual? ~ [Ref] when;

  index: 0;
  inputIndex: 0;

  cloneField: [
    index: object:;;
    index @object @ @object index fieldIsRef [Ref] [newVarOfTheSameType] if
  ];

  fillInputs: [
    inputIndex index @methods @ fieldCount 1 - = [] [
      inputIndex index @methods @ cloneField index @methods @ inputIndex fieldName def
      inputIndex 1 + !inputIndex
      @fillInputs ucall
    ] uif
  ];

  fillMethods: [
    index @methods fieldCount = [] [
      @methods index fieldName "wrap" = ["'wrap' is reserved method name" raiseStaticError] when
      {
        data: Natx;
        0 !inputIndex
        @fillInputs ucall
      }
      index @methods @ fieldCount 1 - index @methods @ cloneField
      {} codeRef
      @methods index fieldName "_IMPL" & private def
      @methods index fieldName "CALL" = [
        [INTERFACE_DATA CALL_IMPL]
        "CALL" def
      ] [
        {
          virtual NAME: @methods index fieldName "_IMPL" &;
          CALL: [INTERFACE_DATA @self NAME callField];
        }
        @methods index fieldName def
      ] uif
      index 1 + !index
      @fillMethods ucall
    ] uif
  ];

  {
    private object: {
      private INTERFACE_DATA: Natx;
      private INTERFACE_SIZE: Natx;

      wrap: [
        impl:;
        data: @impl storageSize mplMalloc @impl addressToReference;
        @data manuallyInitVariable
        @impl @data set
        @data storageAddress !INTERFACE_DATA
        @data storageSize !INTERFACE_SIZE
        [@impl addressToReference manuallyDestroyVariable] !DESTRUCT
        i: 3; [i @self fieldCount 3 - = ~] [
          virtual NAME: @self i 1 + fieldName;
          [@impl addressToReference NAME callField] i @self !
          i 2 + !i
        ] while
        @self
      ];
      @fillMethods ucall

      private DESTRUCT: {data: Natx;} {} {} codeRef;

      private DIE: [
        INTERFACE_DATA 0nx = ~ [
          INTERFACE_DATA DESTRUCT
          INTERFACE_SIZE INTERFACE_DATA mplFree
        ] when
      ];

      private INIT: [
        0nx !INTERFACE_DATA
      ];
    };
    CALL: [@object new];
  }
];
