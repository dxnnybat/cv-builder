# cv-builder

Answer a few questions in the terminal and get a clean, one-page, two-column CV as **HTML and PDF**. Black and white, quiet, easy to read.

![Example CV](previews/product-designer.png)

The people in the examples are made up. Three samples to start from: [product designer](examples/product-designer.json), [frontend developer](examples/frontend-developer.json), [photographer](examples/photographer.json).

## What you need

- Python 3.8 or newer. No packages to install.
- Chrome, Chromium or Edge for the PDF. Without one you still get the HTML, and can save it as PDF with Print.
- Optional: the free font [Inter](https://rsms.me/inter/) installed, for the exact look. Without it the CV uses your system font.

## Make your CV

```bash
git clone https://github.com/dxnnybat/cv-builder.git
cd cv-builder
python3 cv.py init
```

The script asks about you (name, what you do, languages, contacts, projects, jobs, education). Press Enter to skip a question. When you finish, it saves `my-cv.json` and builds `my-cv.html` and `my-cv.pdf`.

Change something later? Edit `my-cv.json` in any text editor and run:

```bash
python3 cv.py build my-cv.json
```

## Try an example first

```bash
python3 cv.py build examples/product-designer.json
```

Open `examples/product-designer.pdf` to see the result.

## The file format

`my-cv.json` is plain JSON. The top fields are `name`, `role`, `website`, `status`, `location`, `about` (a list of paragraphs), `languages` and `contact`. Everything else goes into `sections`: each section has a `title` and `items` with `years`, `title`, `text` and an optional `url`. Add your own section (Awards, Talks) by copying one in the file. Look at an example, it is short.

## Tips

- Keep it to one page: two or three sentences per project or job.
- Write what you did and what changed, not only the job title.
- Use real links. Linked words get a thin underline.

## Notes

This is a small personal tool, not a product. The look is mine, the code is MIT licensed: change anything you like.
