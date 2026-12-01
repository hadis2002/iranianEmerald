/** Local product-page imagery (ingredients & packaging). */

export const INGREDIENT_PHOTO: Record<string, string> = {
  yufka: "/images/ingredients/yufka-cutout.png",
  pistachio: "/images/ingredients/pistachio-cutout.png",
  almond: "/images/ingredients/almond-cutout.png",
  butter: "/images/ingredients/butter-cutout.png",
  sugar: "/images/ingredients/sugar-cutout.png",
  rosewater: "/images/ingredients/rosewater-cutout.png",
  cardamom: "/images/ingredients/cardamom-cutout.png",
  saffron: "/images/ingredients/saffron-cutout.png",
}

export const PACKAGING_PHOTO: Record<string, string> = {
  economic: "/images/packaging/economic.jpg",
  nowruz: "/images/packaging/nowruz.jpg",
  organizational: "/images/packaging/organizational.jpg",
  gift: "/images/packaging/gift.jpg",
  luxury: "/images/packaging/luxury.jpg",
  export: "/images/packaging/export.jpg",
}

export function ingredientPhotoSrc(key: string) {
  return INGREDIENT_PHOTO[key] ?? "/images/ingredients/yufka-cutout.png"
}

export function packagingPhotoSrc(code: string) {
  return PACKAGING_PHOTO[code] ?? "/images/packaging/economic.jpg"
}
