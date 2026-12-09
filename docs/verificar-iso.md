# Como verificar a ISO do StartrakerOS

Toda ISO é publicada com dois arquivos ao lado:

- `startraker-<codinome>-AAAA.MM-x86_64.iso.sha256`: soma de verificação
- `startraker-<codinome>-AAAA.MM-x86_64.iso.sig`: assinatura GPG do projeto

## 1. Importe a chave pública do projeto

```sh
curl -sL https://raw.githubusercontent.com/ugoneiva/startraker/main/docs/startraker-chave-publica.asc | gpg --import
```

Confira se a impressão digital é exatamente esta:

```
A6A1 EB48 4E16 DE34 7FC5  2CE7 9C2D D053 7680 C133
```

## 2. Verifique

```sh
sha256sum -c startraker-*.iso.sha256
gpg --verify startraker-*.iso.sig startraker-*.iso
```

O `gpg` deve mostrar **"Assinatura correta de Startraker Linux"** (a chave foi criada antes de o
sistema se chamar StartrakerOS; a impressão digital acima é o que vale). O aviso de que a chave
"não está certificada" é normal enquanto você não marcar a chave como confiável.

## Pacotes

Os pacotes do repositório `[startraker]` são assinados pela mesma chave (subchave de
assinatura `F1A8 8A74 A5D7 09C4 22FF  BD31 908C 6344 EEED DE54`). O pacote
`startraker-keyring` instala a chave no `pacman`, que recusa qualquer pacote não assinado.
