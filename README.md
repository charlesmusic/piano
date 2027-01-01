# 찰스 피아노

MIDI 건반으로 배우는 피아노 레슨과 연습 게임

https://charlesmusic.github.io/piano/

## 소리

소리 파일은 아래 녹음을 짧게 자르고 크기를 고르게 한 뒤 mp3로 줄여 묶은 것이다. 만드는 방법은 `tools/`에 있다.

- 피아노 `piano-*.bin`: [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3), Alexander Holm, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)
- EP `ep-*.bin`: [jRhodes3d](https://github.com/sfzinstruments/jlearman.jRhodes3d), Jeffrey Learman, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- 스트링 `strings-*.bin`: [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), Versilian Studios, CC0
- 오르간은 파일 없이 앱이 직접 만든다.

소리를 바꿀 때는 파일 이름의 번호를 올린다. 기기에 저장된 옛 파일을 계속 쓰지 않게 하기 위해서다.

## 새 버전 알림

앱을 고쳐 올릴 때마다 `index.html`의 `const VER=` 숫자를 1씩 올린다. 그래야 열려 있거나 옛 화면이 저장된 기기가 새 버전을 알아챈다.
