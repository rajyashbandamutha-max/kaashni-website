// sekkei.in — backend/http-functions.js
// Serves kaashni.co.in from the sekkei.in backend, where the team logs in and manages content.
//
//   GET  https://www.sekkei.in/_functions/kaashniProjects    → projects shown on kaashni.co.in (Work, home, map)
//   GET  https://www.sekkei.in/_functions/kaashniClients     → client logos (home and About)
//   POST https://www.sekkei.in/_functions/kaashniSubmission  → career, partner and contact form entries
//
// If sekkei.in already has a backend/http-functions.js, add these functions to it; don't replace the file.
//
// Collections to create in the sekkei.in CMS (field keys in brackets):
//   KaashniProjects:    Title [title], Slug [slug], Type [type: Residential/Office/Retail/Education],
//                       City [city], Date [date, "YYYY-MM"], Client [client], Architect [architect],
//                       Delivered by [by], Systems [systems], Summary [summary], Story [story],
//                       Cover [cover, Image], Gallery [gallery, Media gallery], Latitude [lat, Number],
//                       Longitude [lng, Number], Published [published, Boolean]
//   KaashniClients:     Name [name], Logo [logo, Image], Order [order, Number], Show [show, Boolean]
//   KaashniSubmissions: Kind [kind], Name [name], Email [email], Phone [phone], City [city], Role [role],
//                       Company [company], Area [area], Link [link], Message [message], Page [page], Received [received]
// Permissions: all three "Admin" only. These functions read and write with suppressAuth, so visitors
// never get direct access to the collections.

import { ok, badRequest, serverError } from 'wix-http-functions';
import wixData from 'wix-data';

const ALLOWED = ['https://www.kaashni.co.in', 'https://kaashni.co.in'];

function headers(request) {
  const origin = request.headers && (request.headers.origin || request.headers.Origin);
  return {
    'Access-Control-Allow-Origin': ALLOWED.includes(origin) ? origin : ALLOWED[0],
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json',
    'Cache-Control': 'public, max-age=300'
  };
}

const pick = (o, keys) => Object.fromEntries(keys.map(k => [k, o[k] === undefined ? null : o[k]]));

export async function get_kaashniProjects(request) {
  try {
    const res = await wixData.query('KaashniProjects').eq('published', true).descending('date').limit(200).find({ suppressAuth: true });
    const items = res.items.map(i => pick(i, ['title', 'slug', 'type', 'city', 'date', 'client', 'architect', 'by', 'systems',
      'summary', 'story', 'cover', 'gallery', 'lat', 'lng', 'published']));
    return ok({ headers: headers(request), body: { items } });
  } catch (e) {
    return serverError({ headers: headers(request), body: { error: 'projects unavailable' } });
  }
}

export async function get_kaashniClients(request) {
  try {
    const res = await wixData.query('KaashniClients').ne('show', false).ascending('order').limit(200).find({ suppressAuth: true });
    const items = res.items.map(i => pick(i, ['name', 'logo', 'order', 'show']));
    return ok({ headers: headers(request), body: { items } });
  } catch (e) {
    return serverError({ headers: headers(request), body: { error: 'clients unavailable' } });
  }
}

const FIELDS = ['kind', 'name', 'email', 'phone', 'city', 'role', 'company', 'area', 'link', 'message', 'page', 'received'];

export async function post_kaashniSubmission(request) {
  const h = headers(request);
  try {
    const body = await request.body.json();
    const entry = {};
    for (const k of FIELDS) if (body[k] !== undefined) entry[k] = String(body[k]).slice(0, 4000);
    if (!['Career', 'Partner', 'Enquiry'].includes(entry.kind)) return badRequest({ headers: h, body: { error: 'kind' } });
    if (!entry.name || !(entry.email || entry.phone)) return badRequest({ headers: h, body: { error: 'name and email or phone required' } });
    await wixData.insert('KaashniSubmissions', entry, { suppressAuth: true });
    return ok({ headers: h, body: { ok: true } });
  } catch (e) {
    return serverError({ headers: h, body: { error: 'could not save' } });
  }
}

// browsers ask first before a cross-site POST
export function options_kaashniSubmission(request) { return ok({ headers: headers(request) }); }
export function options_kaashniProjects(request) { return ok({ headers: headers(request) }); }
export function options_kaashniClients(request) { return ok({ headers: headers(request) }); }
