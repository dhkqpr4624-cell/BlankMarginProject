# GitHub Pages 배포 안내

명령어를 쓰지 않고 GitHub Desktop으로 올리는 방법입니다. 빌드는 GitHub가 대신하므로 컴퓨터에 Node.js를 설치하지 않아도 됩니다.

준비물: GitHub 계정, [GitHub Desktop](https://desktop.github.com)

> 파일이 100개를 넘어 GitHub 웹 화면의 ‘Upload files’로는 한 번에 올릴 수 없습니다. GitHub Desktop을 쓰세요.

## 1. 압축 풀기
ZIP을 풀면 `blank-margin` 폴더가 나옵니다. 폴더를 열었을 때 `package.json`과 `index.html`이 바로 보여야 합니다. 폴더가 두 겹이면 안쪽 폴더를 씁니다.

## 2. 저장소 만들어 올리기
1. GitHub Desktop에 로그인하고 **File → Add local repository**에서 `blank-margin` 폴더를 고릅니다.
2. 저장소가 아니라는 안내가 나오면 **create a repository**를 누르고, 나온 창에서 그대로 **Create repository**를 누릅니다. README와 .gitignore, 라이선스는 추가하지 않습니다.
3. **Publish repository**를 누릅니다. 무료 계정이라면 **Keep this code private**의 체크를 풉니다.

## 3. Pages 켜기 (처음 한 번)
1. github.com에서 저장소를 열고 **Settings → Pages**로 갑니다.
2. **Build and deployment → Source**를 **GitHub Actions**로 바꿉니다.

## 4. 배포 실행
1. **Actions** 탭을 엽니다. Pages를 켜기 전에 자동으로 시작된 첫 실행은 빨간색(실패)일 수 있습니다. 정상입니다.
2. 그 실행을 열고 **Re-run all jobs**를 누릅니다.
3. 초록색 체크가 뜨면 끝입니다. 주소는 `https://아이디.github.io/저장소이름/`이고, Settings → Pages에도 나옵니다.

## 고친 뒤 다시 배포하기
파일을 고치고 GitHub Desktop에서 **Commit to main → Push origin**을 누르면 자동으로 다시 배포됩니다.

## 안 될 때
| 증상 | 해결 |
|---|---|
| deploy 단계만 실패 | 3번 설정을 확인하고 Re-run all jobs |
| Settings → Pages에서 켤 수 없음 | 무료 계정은 저장소가 Public이어야 합니다. Settings → General 맨 아래에서 바꿉니다 |
| Actions 탭에 아무것도 없음 | 숨김 폴더 `.github`가 올라갔는지, `package.json`이 저장소 맨 위에 있는지 확인 |
| build 단계 실패 | 고친 문항이나 코드가 검사를 통과하지 못한 것입니다. 실행 기록에서 빨간 줄을 확인 |
| 예전 화면이 보임 | Ctrl+F5(맥은 Cmd+Shift+R)로 새로 고침 |

## 알아 둘 점
- Pages 사이트는 주소를 아는 누구나 볼 수 있습니다. 저장소가 비공개여도 마찬가지입니다.
- 공개 저장소에서는 소스와 문항의 정답도 볼 수 있습니다.
- 저장 데이터와 학습 기록은 각자의 브라우저에만 남고 GitHub로 전송되지 않습니다. 주소가 바뀌면 이어지지 않으니 메뉴의 ‘저장’에서 파일로 내보내 두세요.

## 명령어를 쓰는 경우
GitHub에서 빈 저장소를 만든 뒤 실행합니다. 이후는 3번부터 같습니다.
```bash
git init -b main
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/아이디/저장소이름.git
git push -u origin main
```

## 빌드 없이 올리기
Actions를 쓸 수 없다면 `dist` 폴더의 **내용물**만 새 저장소에 올리고, Settings → Pages에서 Source를 **Deploy from a branch**, 브랜치를 `main`, 폴더를 `/(root)`로 고릅니다.
