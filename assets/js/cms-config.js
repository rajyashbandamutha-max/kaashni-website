/* Connection to the sekkei.in backend, where projects, clients and form entries are managed after logging in.
   api: the sekkei.in HTTP functions address. It starts working once velo/http-functions.js is added to the sekkei.in site
   (Wix Editor → Code → Backend → http-functions.js) and the site is published.
   Leave it empty and the site uses its built-in projects and clients, and forms open the visitor's email app. */
window.KAASHNI_CMS = {
  api: "https://www.sekkei.in/_functions"
};
