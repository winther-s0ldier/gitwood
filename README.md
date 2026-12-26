# Gitwood

A pixel-art tree that grows from your GitHub contributions, drawn as one animated SVG and refreshed four times a day by GitHub Actions.

![Animated pixel-art tree grown from GitHub contributions](gitwood.svg)

## What you are looking at

| In the scene | Comes from |
|---|---|
| Tree size and branches | Lifetime contributions; the shape is unique to your username |
| Leaves | Season, contribution total and recent activity |
| Red fruit | Totals passed: 100, 500, 1,000, 2,000 and 5,000 |
| Orange fruit | Pull requests merged in the last 30 days |
| Flower colours | Languages you committed in during the last 30 days |
| Strip under the grass | Your last year of contributions, oldest on the left |
| Rainbow (daytime) | A pull request merged or issue closed in the last 24 hours |
| Butterflies and fireflies | More with every star and fork |
| Bird, owl, squirrel, beehive | Unlocked at 500, 500, 1,000 and 2,000 contributions |
| Rain, drooping branches, frost | No recent activity |

Sky and season follow India Standard Time by default.

## Set it up

1. Fork this repository and enable Actions on the fork.
2. Create a personal access token that can read every repository whose languages you want counted, including private and organisation ones. A classic token needs the `repo` scope.
3. Save it as a repository secret named `GH_TOKEN`.
4. Run the **Update Gitwood** workflow once in `initial` mode.
5. Add the image to your profile README:

   ```markdown
   ![Pixel-art tree grown from my GitHub contributions](https://raw.githubusercontent.com/<you>/gitwood/main/gitwood.svg)
   ```

For another timezone, add `--timezone Europe/London` (any IANA name) to the command in `.github/workflows/tree.yml`.

## Run it locally

```sh
pip install -r requirements.txt
python gitwood.py --demo --username 3000 --state demo.json --output demo.svg   # 3,000 made-up contributions
python test_gitwood.py                                                          # self-check, no network
```
