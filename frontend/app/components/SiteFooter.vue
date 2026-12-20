<script setup lang="ts">

const { t } = useI18n()

const { user } = useAuth()
const year = new Date().getFullYear()

const isLoggedIn = computed(() => !!user.value)

</script>



<template>

  <footer class="site-footer" role="contentinfo">

    <div class="site-footer__main container-page">

      <div class="site-footer__grid">

        <div class="site-footer__brand">

          <NuxtLinkLocale to="/" class="site-footer__brand-link">

            <img src="/brand-mark.svg" alt="" width="32" height="32" class="site-footer__mark" />

            <span class="site-footer__brand-name font-display">{{ t("brand.name") }}</span>

          </NuxtLinkLocale>

          <p class="site-footer__kicker">{{ t("brand.kicker") }}</p>

          <p class="site-footer__tagline">{{ t("footer.tagline") }}</p>

        </div>



        <nav class="site-footer__col" :aria-label="t('footer.explore')">

          <p class="site-footer__heading">{{ t("footer.explore") }}</p>

          <ul class="site-footer__links">

            <li><NuxtLinkLocale to="/" class="site-footer__link">{{ t("nav.home") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/terms" class="site-footer__link">{{ t("commerce.terms") }}</NuxtLinkLocale></li>
            <li><NuxtLinkLocale to="/about" class="site-footer__link">{{ t("nav.about") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/articles" class="site-footer__link">{{ t("nav.articles") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/contact" class="site-footer__link">{{ t("nav.contact") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/support" class="site-footer__link">{{ t("nav.support") }}</NuxtLinkLocale></li>

          </ul>

        </nav>



        <nav class="site-footer__col" :aria-label="t('footer.shop')">

          <p class="site-footer__heading">{{ t("footer.shop") }}</p>

          <ul class="site-footer__links">

            <li><NuxtLinkLocale to="/product" class="site-footer__link">{{ t("nav.product") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/cart" class="site-footer__link">{{ t("nav.cart") }}</NuxtLinkLocale></li>

            <li>
              <NuxtLinkLocale to="/track-order" class="site-footer__link">{{ t("nav.track") }}</NuxtLinkLocale>
            </li>

          </ul>

        </nav>



        <nav class="site-footer__col" :aria-label="t('footer.services')">

          <p class="site-footer__heading">{{ t("footer.services") }}</p>

          <ul class="site-footer__links">

            <li><NuxtLinkLocale to="/wholesale" class="site-footer__link">{{ t("nav.wholesale") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/export" class="site-footer__link">{{ t("nav.export") }}</NuxtLinkLocale></li>

          </ul>

        </nav>



        <nav v-if="isLoggedIn" class="site-footer__col" :aria-label="t('footer.account')">

          <p class="site-footer__heading">{{ t("footer.account") }}</p>

          <ul class="site-footer__links">

            <li>

              <NuxtLinkLocale to="/orders" class="site-footer__link" data-testid="footer-orders">

                {{ t("nav.myOrders") }}

              </NuxtLinkLocale>

            </li>

            <li><NuxtLinkLocale to="/account" class="site-footer__link">{{ t("nav.account") }}</NuxtLinkLocale></li>

            <li><NuxtLinkLocale to="/tickets" class="site-footer__link">{{ t("nav.tickets") }}</NuxtLinkLocale></li>

          </ul>

        </nav>

      </div>

    </div>



    <div class="site-footer__legal">

      <div class="container-page site-footer__legal-inner">

        <p class="site-footer__copyright" dir="ltr">
          <span class="site-footer__copy-year"><span aria-hidden="true">©</span>{{ "\u00a0" }}{{ year }}</span>
          <span dir="auto" class="site-footer__copy-body">{{ t("brand.name") }}. {{ t("footer.rights") }}</span>
        </p>
        <a href="https://db-ip.com" rel="noopener noreferrer" class="site-footer__link text-xs">IP Geolocation by DB-IP</a>

      </div>

    </div>

  </footer>

</template>


