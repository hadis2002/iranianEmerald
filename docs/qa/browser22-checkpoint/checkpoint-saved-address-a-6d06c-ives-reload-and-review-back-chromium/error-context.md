# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: checkpoint.spec.ts >> saved address and profile prefill, request draft survives reload and review/back
- Location: tests\e2e\checkpoint.spec.ts:6:1

# Error details

```
Test timeout of 60000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=f2e3]:
  - link "Skip to content" [ref=f2e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=f2e5]:
    - generic [ref=f2e6]:
      - link "Negin Sabz Iran" [ref=f2e7] [cursor=pointer]:
        - /url: /en
      - navigation "Main" [ref=f2e9]:
        - link "Baklava" [ref=f2e10] [cursor=pointer]:
          - /url: /en/product
        - link "Wholesale" [ref=f2e11] [cursor=pointer]:
          - /url: /en/wholesale
        - link "Export" [ref=f2e12] [cursor=pointer]:
          - /url: /en/export
        - link "Journal" [ref=f2e13] [cursor=pointer]:
          - /url: /en/articles
        - link "About" [ref=f2e14] [cursor=pointer]:
          - /url: /en/about
      - generic [ref=f2e15]:
        - button "Appearance" [ref=f2e17] [cursor=pointer]
        - link "Cart" [ref=f2e21] [cursor=pointer]:
          - /url: /en/cart
        - button "Notifications" [ref=f2e26] [cursor=pointer]:
          - generic [ref=f2e29]: 9+
        - button "L Leila Karimi" [ref=f2e31] [cursor=pointer]:
          - generic [ref=f2e32]: L
          - generic [ref=f2e33]: Leila Karimi
  - main [ref=f2e36]:
    - generic [ref=f2e37]:
      - heading "International wholesale · USD" [level=1] [ref=f2e38]
      - generic [ref=f2e40]:
        - strong [ref=f2e41]: Damghan Baklava
        - paragraph [ref=f2e42]: We will review your request and send a proforma before payment.
      - generic [ref=f2e43]:
        - generic [ref=f2e44]:
          - paragraph [ref=f2e45]: Your request is reviewed before a final price is issued. Full payment follows the approved documents.
          - list [ref=f2e46]:
            - listitem [ref=f2e47]: 1 · Your details
            - listitem [ref=f2e48]: 2 · Delivery
            - listitem [ref=f2e49]: 3 · Quantity & packaging
            - listitem [ref=f2e50]: 4 · Review your request
          - status [ref=f2e51]: Draft saved for this browser session
        - group [ref=f2e52]:
          - generic [ref=f2e53]:
            - generic [ref=f2e54]:
              - combobox
              - combobox [ref=f2e55] [cursor=pointer]:
                - generic [ref=f2e56]: Türkiye
            - generic [ref=f2e59]:
              - combobox [active]
              - combobox [ref=f2e60] [cursor=pointer]:
                - generic [ref=f2e61]: Province
            - generic [ref=f2e64]:
              - combobox
              - combobox [ref=f2e65] [cursor=pointer]:
                - generic [ref=f2e66]: Istanbul
          - generic [ref=f2e69]:
            - text: Exact address
            - textbox "Exact address" [ref=f2e70]:
              - /placeholder: Address
              - text: Synthetic QA address, not a delivery destination
        - generic [ref=f2e71]:
          - button "Back" [ref=f2e72] [cursor=pointer]
          - button "Next" [ref=f2e73] [cursor=pointer]
  - contentinfo [ref=f2e74]:
    - generic [ref=f2e76]:
      - generic [ref=f2e77]:
        - link "Negin Sabz Iran" [ref=f2e78] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e80]: A Taste of Authentic Iran
        - paragraph [ref=f2e81]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e82]:
        - paragraph [ref=f2e83]: Explore
        - list [ref=f2e84]:
          - listitem [ref=f2e85]:
            - link "Home" [ref=f2e86] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e87]:
            - link "Sales terms and customer rights" [ref=f2e88] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e89]:
            - link "About" [ref=f2e90] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e91]:
            - link "Journal" [ref=f2e92] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e93]:
            - link "Contact" [ref=f2e94] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e95]:
            - link "Support" [ref=f2e96] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e97]:
        - paragraph [ref=f2e98]: Shop
        - list [ref=f2e99]:
          - listitem [ref=f2e100]:
            - link "Baklava" [ref=f2e101] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e102]:
            - link "Cart" [ref=f2e103] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e104]:
            - link "Track order" [ref=f2e105] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e106]:
        - paragraph [ref=f2e107]: Services
        - list [ref=f2e108]:
          - listitem [ref=f2e109]:
            - link "Wholesale" [ref=f2e110] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e111]:
            - link "Export" [ref=f2e112] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e113]:
        - paragraph [ref=f2e114]: Your account
        - list [ref=f2e115]:
          - listitem [ref=f2e116]:
            - link "My orders" [ref=f2e117] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e118]:
            - link "Account" [ref=f2e119] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e120]:
            - link "Tickets" [ref=f2e121] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e123]:
      - paragraph [ref=f2e124]:
        - generic [ref=f2e125]: © 2026
        - generic [ref=f2e126]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e127] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e129] [cursor=pointer]
```