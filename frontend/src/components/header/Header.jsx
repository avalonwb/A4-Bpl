import { Button } from 'antd';
import './Header.scss';

const Header = () => {
  return (
    <header className="app-header flex h-[60px] items-center justify-between px-4 md:px-6">
        <div className="header-left">
        <span className="welcome-text text-base font-medium text-white">欢迎, 18121339701!</span>
      </div>
      <div className="header-right">
        <Button className="logout-btn" danger type="primary" size="middle">
          退出
        </Button>
      </div>
    </header>
  );
};

export default Header;