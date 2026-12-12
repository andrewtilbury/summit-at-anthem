<?php
// This route belongs only to the isolated Summit preview.
defined('ABSPATH') || exit;
add_action('template_redirect', function () {
    if (!isset($_GET['summit_preview_form']) || wp_parse_url(home_url(), PHP_URL_HOST) !== 'summitatanthem.wpenginepowered.com') {
        return;
    }
    $id = filter_input(INPUT_GET, 'summit_preview_form', FILTER_VALIDATE_INT);
    $forms = [3 => 'en', 4 => 'en', 5 => 'es', 6 => 'es'];
    if (!isset($forms[$id]) || !shortcode_exists('fluentform')) {
        wp_die('Preview form unavailable.', '', ['response' => 404]);
    }
    nocache_headers();
    header('X-Robots-Tag: noindex, nofollow');
    header('Referrer-Policy: no-referrer');
    header("Content-Security-Policy: frame-ancestors 'self'; form-action 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'");
    show_admin_bar(false);
    $es = $forms[$id] === 'es';
    $form = do_shortcode('[fluentform id="' . $id . '"]');
    $assets = get_template_directory_uri() . '/preview/assets/';
    ?>
    <!doctype html><html lang="<?php echo esc_attr($forms[$id]); ?>"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title><?php echo $es ? 'Formulario de prueba' : 'Preview form'; ?></title>
    <?php wp_head(); ?><link rel="stylesheet" href="<?php echo esc_url($assets . 'summit-frame.css'); ?>"></head><body>
    <main><p><?php echo $es ? 'Use solo datos ficticios. WordPress guarda las pruebas. El equipo del edificio no recibe estas solicitudes.' : 'Use fictional details only. WordPress saves test entries. These requests do not reach the building team.'; ?></p>
    <?php echo $form; ?></main><?php wp_footer(); ?><script src="<?php echo esc_url($assets . 'summit-frame.js'); ?>" defer></script></body></html>
    <?php
    exit;
}, 0);
