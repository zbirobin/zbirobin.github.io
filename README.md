## 1. Install prerequisites

### Ruby
- **macOS / Linux**: Ruby is usually preinstalled.
- **Windows**: Install **Ruby+Devkit (x64)** from https://rubyinstaller.org  
  - Enable **“Add Ruby executables to PATH”**
  - Install the **MSYS2 development toolchain** when prompted

Verify installation:
```bash
ruby -v
```

### Jekyll and Bundler

All in Ruby terminal:

```bash
gem install bundler jekyll
```

> **Linux note:** If you get `Gem::FilePermissionError` (no write permission for `/var/lib/gems/...`), don't use `sudo`. Install gems into your home directory instead:
>
> ```bash
> echo 'export GEM_HOME="$HOME/gems"' >> ~/.bashrc
> echo 'export PATH="$HOME/gems/bin:$PATH"' >> ~/.bashrc
> source ~/.bashrc
> gem install bundler jekyll
> ```
>
> **macOS note:** the preinstalled Ruby (2.6) is too old and its gem folder needs `sudo`. Install a current Ruby with Homebrew and put it first on your PATH (e.g. in `~/.zshrc`):
>
> ```bash
> brew install ruby
> export PATH="/opt/homebrew/opt/ruby/bin:/opt/homebrew/lib/ruby/gems/4.0.0/bin:$PATH"
> bundle config set --local path vendor/bundle   # install gems inside the project, no sudo
> ```
>
> On Ruby 2.7, use `gem install jekyll bundler:2.4.22` instead, since newer Bundler versions require Ruby 3.0 or newer. A version manager such as [rbenv](https://github.com/rbenv/rbenv) with a current Ruby avoids both issues.

Verify:

```bash
bundle -v
jekyll -v
```

## 2. Clone the repository

```bash
git clone https://github.com/zbirobin/zbirobin.github.io.git
cd zbirobin.github.io
```

## 3. Install site dependencies

```bash
bundle install
```

## 4. Serve the site locally

```bash
bundle exec jekyll serve
```
