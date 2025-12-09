{ pkgs }: {
  deps = with pkgs; [
    (python313.withPackages (p: with p; [
      pillow
      tkinter
      sv-ttk
      requests
      opencv-python
      numpy
    ]))
  ];
}
