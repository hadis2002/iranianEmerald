import { initClientCart } from "~/composables/useCart"



export default defineNuxtPlugin({

  name: "cart-hydrate",

  enforce: "pre",

  setup() {

    initClientCart()

  },

})

