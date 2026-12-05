<?php

class SiteMap
{
    public function localServices()
    {
        require_once BASE_PATH . '/app/Support/mazandaran-service-guides.php';
        $db = new DataBase();
        $rows = $db->select('SELECT slug FROM cities WHERE status = 1 ORDER BY slug')->fetchAll();
        header('Content-Type: application/xml; charset=UTF-8');
        echo '<?xml version="1.0" encoding="UTF-8"?>', "\n",
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">';
        foreach ($rows as $row) {
            $city = $row['slug'];
            if (!isset(ALO_LOCAL_GUIDES[$city])) continue;
            $base = 'https://alotamiratchi.ir/';
            echo '<url><loc>', $base, 'services-in-', $city, '</loc></url>';
            foreach (array_keys(ALO_LOCAL_GUIDES[$city]) as $service) {
                echo '<url><loc>', $base, $service, '-repair-in-', $city, '</loc></url>';
            }
        }
        echo '</urlset>';
    }

    public function city()
    {
        $db = new DataBase();
        $dataSeo = $db->getLastInsert('seo');
$dataHeader = $db->getLastInsert('header');
$dataFooter = $db->getLastInsert('footer');
        $get = $db->select('SELECT * FROM cities')->fetchAll();
        require_once BASE_PATH . '/mapcity/sitemap.php';
    }
    public function post(){
        $db = new DataBase();
        $dataSeo = $db->getLastInsert('seo');
$dataHeader = $db->getLastInsert('header');
$dataFooter = $db->getLastInsert('footer');
        $get = $db->select('SELECT * FROM posts WHERE status = 1')->fetchAll();
        require_once BASE_PATH . '/mappost/sitemap.php';
    }
    public function brand()
    {
        $db = new DataBase();
        $dataSeo = $db->getLastInsert('seo');
$dataHeader = $db->getLastInsert('header');
$dataFooter = $db->getLastInsert('footer');
        $get = $db->select('SELECT * FROM post_brand WHERE status = 1')->fetchAll();
        require_once BASE_PATH . '/mapbrand/sitemap.php';
    }
}