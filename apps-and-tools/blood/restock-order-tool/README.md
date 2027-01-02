# Blood: build a restock order tool

Part of [frudevplus](../../../README.md). Get just this project:

```bash
git clone --depth 1 https://github.com/fru-dev3/frudevplus.git
cd frudevplus/apps-and-tools/blood/restock-order-tool
```

Companion files for the tutorial "Blood Tutorial: Build a Working Program From Scratch (Beginner, Step by Step)". Kettle Ridge is a made-up camping store and all data is made up.

## What is in this folder

- `code/`: every step of `main.blood`, in film order. `step-7-finished.blood` is the finished program.
- `data/stock.csv`: six made-up products (name, how many we have, how many we want).
- `answer-key.md`: what each step should show.

## Versions in the film

Blood 0.0.30. Blood is early pre-alpha and changes a lot, so a newer version may behave differently. It needs a Mac with Apple Silicon and macOS 15 or newer with Apple's command line tools, or a Linux computer. Windows support is experimental.

## Steps, in film order

### 1. Install Blood

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
```

The first line installs the newest release into `~/.blood`.

### 2. Make the project

```bash
blood new restock
cd restock
blood run
blood test
```

Open the folder in any editor. The VS Code extension for colours is optional; its setup is in Blood's repository under [editors](https://github.com/anomalyco/blood/tree/main/editors).

### 3. Follow the steps

For each step, replace `main.blood` with the file from `code/` (or type the change yourself), then run the command.

| Step file | Command | What it shows |
|---|---|---|
| `step-1-boxes-with-bug.blood` | `blood test` | A first function and a test that passes |
| `step-2-blood-finds-the-bug.blood` | `blood test` | A test that picks numbers finds the bug |
| `step-3-fixed.blood` | `blood test` | The fix: add 11 before dividing |
| `step-4a-item-trap.blood` | `blood test` | A number that cannot go below zero stops the test |
| `step-4b-item.blood` | `blood test` | The fixed item function |
| `step-5a-forgot-question-mark.blood` | `blood check` | What happens when a failure is not handled |
| `step-5b-order-list.blood` | `blood test` | The order list and its test |
| `step-6a-reads-the-file.blood` | `blood run` | Reading `stock.csv` (copy it from `data/` into `restock` first) |
| `step-6b-no-permission.blood` | `blood run` | A function without permission cannot read files |
| `step-7-finished.blood` | `blood run` | A friendly message for a bad line |

To see the bad line message, add the line `Mug,x,3` to `stock.csv`, run, then remove it.

### 4. Build one program file

```bash
blood build
./restock
```

Run it from the folder that holds `stock.csv`.

## Try next

Give each product its own box size.

## Links

- Blood: [blood-lang.org](https://blood-lang.org)
- Source: [github.com/anomalyco/blood](https://github.com/anomalyco/blood)
