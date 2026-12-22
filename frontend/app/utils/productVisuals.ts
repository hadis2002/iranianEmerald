/** Local product-page imagery (ingredients & packaging). */

export const INGREDIENT_PHOTO: Record<string, string> = {
  yufka: "/media/ingredients/yufka-cutout.png.webp",
  pistachio: "/media/ingredients/pistachio-cutout.png.webp",
  almond: "/media/ingredients/almond-cutout.png.webp",
  butter: "/media/ingredients/butter-cutout.png.webp",
  sugar: "/media/ingredients/sugar-cutout.png.webp",
  rosewater: "/media/ingredients/rosewater-cutout.png.webp",
  cardamom: "/media/ingredients/cardamom-cutout.png.webp",
  saffron: "/media/ingredients/saffron-cutout.png.webp",
}

export const PACKAGING_PHOTO: Record<string, string> = {
  economic: "/media/packaging/economic.jpg.webp",
  nowruz: "/media/packaging/nowruz.jpg.webp",
  organizational: "/media/packaging/organizational.jpg.webp",
  gift: "/media/packaging/gift.jpg.webp",
  luxury: "/media/packaging/luxury.jpg.webp",
  export: "/media/packaging/export.jpg.webp",
}

export function ingredientPhotoSrc(key: string) {
  return INGREDIENT_PHOTO[key] ?? "/media/ingredients/yufka-cutout.png.webp"
}

export function packagingPhotoSrc(code: string, image?:string|null) {
  if(image && /^\/media\/packaging\/[A-Za-z0-9][A-Za-z0-9_.-]*\.(webp|png|jpg|jpeg)$/.test(image))return image
  return PACKAGING_PHOTO[code] ?? "/media/packaging/economic.jpg.webp"
}
