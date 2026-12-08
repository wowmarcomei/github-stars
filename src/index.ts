import { Hono } from 'hono';
import indexHtml from './pages/index.html';
import stars from '../data/stars.json';

const app = new Hono();

app.use('*', async (c, next) => {
  await next();
  c.header('X-Content-Type-Options', 'nosniff');
  c.header('Referrer-Policy', 'no-referrer');
  c.header('X-Frame-Options', 'DENY');
});

app.get('/favicon.ico', (c) => c.body(null, 204));

app.get('/', (c) =>
  c.html(indexHtml, 200, {
    'Cache-Control': 'public, max-age=60',
  }),
);

// Whole catalog is static until the next deploy. The browser filters and sorts it.
app.get('/api/stars', (c) =>
  c.json(
    { total: stars.length, repos: stars },
    200,
    { 'Cache-Control': 'public, max-age=300' },
  ),
);

app.notFound((c) => c.text('Not found', 404));

export default app;
