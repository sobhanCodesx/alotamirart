<?php
declare(strict_types=1);

const ALO_MAZANDARAN_STOVE_PHONE = '09399831986';

function aloStoveArea(string $text): bool
{
    $text = strtr(rawurldecode($text), ['‌' => ' ', 'ي' => 'ی', 'ك' => 'ک', '-' => ' ', '_' => ' ']);
    return preg_match('~(?<![\p{L}\p{N}])(?:بابل|بابلسر|آمل|چمستان|نور|رویان|سرخ\s*رود|ایزد\s*شهر|babol|babolsar|amol|chamestan|noor|nour|royan|sorkh\s*r(?:ou|oo|u)d|[ei]zad\s*shahr)(?![\p{L}\p{N}])~iu', $text) === 1;
}

function aloMazandaranStovePost(array $post): bool
{
    $text = rawurldecode(strip_tags(($post['title'] ?? '') . ' ' . ($post['slug'] ?? '')));
    $text = strtr($text, ['‌' => ' ', 'ي' => 'ی', 'ك' => 'ک', '-' => ' ', '_' => ' ']);
    if (preg_match('~(?:اجاق|فر)\s*(?:برقی|القایی)|induction|electric\s*(?:stove|oven|cooktop)~iu', $text)) {
        return false;
    }
    return aloStoveArea($text)
        && preg_match('~(?<![\p{L}\p{N}])(?:اجاق(?:\s*گاز(?:ی)?)?|گاز\s*(?:رومیزی|صفحه\s*ای|مبله|فردار)|فر\s*گاز(?:ی)?|stoves?|cooktops?|gas\s*(?:range|hob|cooker)|oven)(?![\p{L}\p{N}])~iu', $text) === 1;
}
