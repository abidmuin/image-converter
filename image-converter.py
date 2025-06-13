import os
from tkinter import Tk, Label, Button, Entry, filedialog, StringVar, OptionMenu, messagebox, Checkbutton, BooleanVar
from PIL import Image, ImageOps


def browse_images():
    files = filedialog.askopenfilenames(
        title="Select Image Files",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg *.JPG *.PNG *.JPEG")]
    )
    if files:
        file_paths.set("\n".join(files))


def select_output_dir():
    directory = filedialog.askdirectory()
    if directory:
        output_dir.set(directory)


def convert_images():
    files = file_paths.get().splitlines()
    if not files:
        messagebox.showerror("No files", "Please select at least one image.")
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
        try:
            img = ImageOps.exif_transpose(Image.open(f))

            if grayscale_var.get():
                img = img.convert("L")  # Grayscale
            else:
                # Keep alpha for PNG, else convert to RGB
                if format_selected.lower() == "png":
                    img = img.convert("RGBA")
                else:
                    img = img.convert("RGB")

            # Resize image
            width, height = img.size
            img = img.resize(
                (width * resize_percent // 100, height * resize_percent // 100),
                Image.Resampling.LANCZOS
            )

            # Flatten if converting to JPEG and image has alpha channel
            if format_selected.lower() in ["jpg", "jpeg"] and img.mode == "RGBA":
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])  # Use alpha channel as mask
                img = background

            # Strip metadata
            img.info.pop("exif", None)
            img.info.pop("icc_profile", None)

            filename = os.path.splitext(os.path.basename(f))[0]
            out_path = os.path.join(out_dir, f"{filename}_converted.{format_selected.lower()}")

            save_kwargs = {
                "format": format_selected,
                "quality": quality,
                "optimize": True,
            }

            # Use progressive for JPEGs
            if format_selected.lower() in ["jpg", "jpeg"]:
                save_kwargs["progressive"] = True

            img.save(out_path, **save_kwargs)

        except Exception as e:
            messagebox.showerror("Error", f"Error processing {f}:\n{e}")
            return

    messagebox.showinfo("Success", "All images have been converted and saved!")


# GUI Setup
root = Tk()
root.title("Image Converter")

file_paths = StringVar()
output_dir = StringVar()
resize_var = StringVar(value="75")
quality_var = StringVar(value="80")
format_var = StringVar(value="JPEG")
grayscale_var = BooleanVar(value=False)
strip_metadata_var = BooleanVar(value=True)

Label(root, text="Selected Images:").grid(row=0, column=0, sticky="e")
Entry(root, textvariable=file_paths, width=50).grid(row=0, column=1)
Button(root, text="Browse", command=browse_images).grid(row=0, column=2)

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

Button(root, text="Convert Images", command=convert_images).grid(row=7, column=1, pady=10)

root.mainloop()

