{
  description = "Anydive dev environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      system = "aarch64-darwin";
      pkgs = import nixpkgs {
        inherit system;
      };

    in {
      devShells.${system}.default = pkgs.mkShell rec {
        packages = [
          pkgs.python313
          pkgs.python313Packages.python-lsp-server
          pkgs.uv
          pkgs.ollama
        ];
      };
    };
}
