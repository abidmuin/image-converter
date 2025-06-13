import os
from tkinter import (
    Tk, Label, Button, Entry, filedialog, StringVar, OptionMenu, messagebox, Checkbutton, BooleanVar
)
from PIL import Image, ImageOps
from pdf2image import convert_from_path

def browse_files():
    files = filedialog.askopenfilenames(
        title="Select Image or PDF Files",
        filetypes=[("Image or PDF Files", "*.png *.jpg *.jpeg *.pdf *.JPG *.PNG *.JPEG *.PDF")]
    )
    if files:
        file_paths.set("\n".join(files))

def select_output_dir():
    directory = filedialog.askdirectory()
    if directory:
        output_dir.set(directory)

def convert_files():
    files = file_paths.get().splitlines()
    if not files:
        messagebox.showerror("No files", "Please select at least one image or PDF file.")
        return

    try:
        resize_percent = int(resize_var.get())
        quality = int(quality_var.get())
    except ValueError:
        messagebox.showerror("Invalid input", "Resize and Quality must be numbers.")
        return

    format_selected = format_var.get()
    out_dir = output_dir.get()
    if not out_dir:
        messagebox.showerror("No Output Directory", "Please select an output directory.")
        return

    for f in files:
        ext = os.path.splitext(f)[1].lower()
        try:
            if ext == ".pdf":
                images = convert_from_path(f, dpi=200)
                base_filename = os.path.splitext(os.path.basename(f))[0]
                for i, img in enumerate(images):
                    img = img.convert("L") if grayscale_var.get() else img.convert("RGB")
                    width, height = img.size
                    img = img.resize(
                        (width * resize_percent // 100, height * resize_percent // 100),
                        Image.Resampling.LANCZOS
                    )
                    out_path = os.path.join(out_dir, f"{base_filename}_page_{i + 1}.{format_selected.lower()}")
                    img.save(out_path, format=format_selected, quality=quality, optimize=True, progressive=True)
            else:
                img = ImageOps.exif_transpose(Image.open(f))

                if grayscale_var.get():
                    img = img.convert("L")
                else:
                    if format_selected.lower() == "png":
                        img = img.convert("RGBA")
                    else:
                        img = img.convert("RGB")

                width, height = img.size
                img = img.resize(
                    (width * resize_percent // 100, height * resize_percent // 100),
                    Image.Resampling.LANCZOS
                )

                if format_selected.lower() in ["jpg", "jpeg"] and img.mode == "RGBA":
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    img = background

                if strip_metadata_var.get():
                    img.info.pop("exif", None)
                    img.info.pop("icc_profile", None)

                filename = os.path.splitext(os.path.basename(f))[0]
                out_path = os.path.join(out_dir, f"{filename}_converted.{format_selected.lower()}")

                save_kwargs = {
                    "format": format_selected,
                    "quality": quality,
                    "optimize": True,
                }
                if format_selected.lower() in ["jpg", "jpeg"]:
                    save_kwargs["progressive"] = True

                img.save(out_path, **save_kwargs)

        except Exception as e:
            messagebox.showerror("Error", f"Error processing {f}:\n{e}")
            return

    messagebox.showinfo("Success", "All files have been converted and saved!")


# GUI Setup
root = Tk()
root.title("Image & PDF Converter")

file_paths = StringVar()
output_dir = StringVar()
resize_var = StringVar(value="75")
quality_var = StringVar(value="80")
format_var = StringVar(value="JPEG")
grayscale_var = BooleanVar(value=False)
strip_metadata_var = BooleanVar(value=True)

Label(root, text="Selected Files:").grid(row=0, column=0, sticky="e")
Entry(root, textvariable=file_paths, width=50).grid(row=0, column=1)
Button(root, text="Browse", command=browse_files).grid(row=0, column=2)

Label(root, text="Output Directory:").grid(row=1, column=0, sticky="e")
Entry(root, textvariable=output_dir, width=50).grid(row=1, column=1)
Button(root, text="Select", command=select_output_dir).grid(row=1, column=2)

Label(root, text="Resize (%):").grid(row=2, column=0, sticky="e")
Entry(root, textvariable=resize_var).grid(row=2, column=1, sticky="w")

Label(root, text="Quality (1–100):").grid(row=3, column=0, sticky="e")
Entry(root, textvariable=quality_var).grid(row=3, column=1, sticky="w")

Label(root, text="Convert to Format:").grid(row=4, column=0, sticky="e")
OptionMenu(root, format_var, "PNG", "JPEG", "JPG").grid(row=4, column=1, sticky="w")

Checkbutton(root, text="Grayscale", variable=grayscale_var).grid(row=5, column=1, sticky="w")
Checkbutton(root, text="Strip Metadata", variable=strip_metadata_var).grid(row=6, column=1, sticky="w")

Button(root, text="Convert Files", command=convert_files).grid(row=7, column=1, pady=10)

root.mainloop()

