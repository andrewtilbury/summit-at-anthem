<?php
/**
 * Plugin Name: Summit at Anthem – leasing updates
 * Description: Sends explicitly opted-in leasing inquiries to the configured Flodesk segment.
 * Version: 0.1.0
 */
defined('ABSPATH') || exit;

function summit_flodesk_ready() {
    return defined('SUMMIT_FLODESK_ENABLED') && SUMMIT_FLODESK_ENABLED === true
        && defined('SUMMIT_LEASING_FORM_IDS') && is_array(SUMMIT_LEASING_FORM_IDS)
        && defined('SUMMIT_FLODESK_API_KEY') && SUMMIT_FLODESK_API_KEY
        && defined('SUMMIT_FLODESK_SEGMENT_ID') && SUMMIT_FLODESK_SEGMENT_ID;
}

function summit_flodesk_opted_in($fields) {
    return in_array('yes', (array) ($fields['updates'] ?? []), true);
}

add_action('fluentform/submission_inserted', function ($entry_id, $fields, $form) {
    if (summit_flodesk_ready() && in_array((int) $form->id, SUMMIT_LEASING_FORM_IDS, true)
        && summit_flodesk_opted_in($fields)) {
        wp_schedule_single_event(time() + 10, 'summit_flodesk_dispatch', [(int) $entry_id, 0]);
    }
}, 10, 3);

function summit_flodesk_api($method, $path, $payload = null) {
    $args = [
        'method' => $method, 'redirection' => 0, 'timeout' => 12,
        'user-agent' => 'Summit at Anthem (summitatanthem.com)',
        'headers' => ['Authorization' => 'Basic ' . base64_encode(SUMMIT_FLODESK_API_KEY . ':'),
                      'Content-Type' => 'application/json']
    ];
    if ($payload !== null) {
        $args['body'] = wp_json_encode($payload);
    }
    return wp_remote_request('https://api.flodesk.com/v1/subscribers' . $path, $args);
}

add_action('summit_flodesk_dispatch', function ($entry_id, $attempt) {
    if (!summit_flodesk_ready() || !function_exists('fluentFormApi')) {
        return;
    }
    global $wpdb;
    $entry = $wpdb->get_row($wpdb->prepare(
        "SELECT form_id, response FROM {$wpdb->prefix}fluentform_submissions WHERE id = %d", $entry_id
    ));
    if (!$entry || !in_array((int) $entry->form_id, SUMMIT_LEASING_FORM_IDS, true)) {
        return;
    }
    $fields = json_decode($entry->response, true);
    if (!is_array($fields) || !summit_flodesk_opted_in($fields) || !is_email($fields['email'] ?? '')) {
        return;
    }
    $email = $fields['email'];
    $path = '/' . rawurlencode($email);
    $response = summit_flodesk_api('GET', $path);
    $status = (int) wp_remote_retrieve_response_code($response);
    $payload = ['segment_ids' => [SUMMIT_FLODESK_SEGMENT_ID]];
    if ($status === 404) {
        $response = summit_flodesk_api('POST', '', $payload + ['email' => $email, 'double_optin' => true]);
    } elseif ($status === 200) {
        $subscriber = json_decode(wp_remote_retrieve_body($response), true);
        if (($subscriber['status'] ?? '') !== 'active') {
            return;
        }
        $response = summit_flodesk_api('POST', $path . '/segments', $payload);
    }
    $status = (int) wp_remote_retrieve_response_code($response);
    if ($status >= 200 && $status < 300) {
        return;
    }
    if (($status === 0 || $status === 429 || $status >= 500) && $attempt < 4) {
        wp_schedule_single_event(time() + 120 * (2 ** $attempt), 'summit_flodesk_dispatch', [$entry_id, $attempt + 1]);
    } else {
        error_log(sprintf('Summit Flodesk entry %d requires review (HTTP %d).', $entry_id, $status));
    }
}, 10, 2);
