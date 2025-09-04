import HtmlIcon from "../assets/icons/html.svg";
import JsIcon from '../assets/icons/javascript.svg';
import ReactIcon from '../assets/icons/react.svg';
import VueIcon from '../assets/icons/vuejs.svg';
import NextjsIcon from '../assets/icons/nextjs.svg';

import PhpIcon from '../assets/icons/php.svg';
import PythonIcon from '../assets/icons/python.svg';
import NodeIcon from '../assets/icons/nodejs.svg';
import LaravelIcon from '../assets/icons/laravel.svg';
import DjangoIcon from '../assets/icons/django.svg';

import LinuxIcon from '../assets/icons/linux.svg';
import BashIcon from '../assets/icons/bash.svg';
import UbuntuIcon from '../assets/icons/ubuntu.svg';
import PostgresIcon from '../assets/icons/postgres.svg';
import MysqlIcon from '../assets/icons/mysql.svg';
import KafkaIcon from '../assets/icons/apachekafka.svg';

import DockerIcon from '../assets/icons/docker.svg';
import K8sIcon from '../assets/icons/kubernetes.svg';
import TerraformIcon from '../assets/icons/terraform.svg';
import OpenshiftIcon from '../assets/icons/openshift.svg';
import CpanelIcon from '../assets/icons/cpanel.svg';
import WordpressIcon from '../assets/icons/wordpress.svg';

export const categoryIconMap: Record<string, React.FC<any>> = {
  html: HtmlIcon, javascript: JsIcon, react: ReactIcon, vuejs: VueIcon, 'next.js': NextjsIcon, nextjs: NextjsIcon,
  php: PhpIcon, python: PythonIcon, nodejs: NodeIcon, node: NodeIcon, laravel: LaravelIcon, django: DjangoIcon,
  linux: LinuxIcon, bash: BashIcon, ubuntu: UbuntuIcon, postgres: PostgresIcon, postgresql: PostgresIcon,
  mysql: MysqlIcon, 'apache kafka': KafkaIcon, kafka: KafkaIcon,
  docker: DockerIcon, kubernetes: K8sIcon, terraform: TerraformIcon, openshift: OpenshiftIcon, cpanel: CpanelIcon, wordpress: WordpressIcon,
};

export function iconForCategory(name: string) {
  if (!name) return null;
  const key = name.trim().toLowerCase();
  return categoryIconMap[key] ?? null;
}
