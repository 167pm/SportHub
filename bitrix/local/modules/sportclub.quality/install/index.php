<?php

use Bitrix\Main\ModuleManager;

class sportclub_quality extends CModule
{
    public $MODULE_ID = 'sportclub.quality';
    public $MODULE_VERSION = '1.0.0';
    public $MODULE_VERSION_DATE = '2026-10-01 00:00:00';
    public $MODULE_NAME = 'Контроль качества сервиса и оценка компетенций';
    public $MODULE_DESCRIPTION = 'Модуль анкетирования клиентов, расчёта компетенций и рейтингов сотрудников спортивных клубов.';

    public function DoInstall(): void
    {
        ModuleManager::registerModule($this->MODULE_ID);
    }

    public function DoUninstall(): void
    {
        ModuleManager::unRegisterModule($this->MODULE_ID);
    }
}
