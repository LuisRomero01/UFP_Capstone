import { useState } from 'react';
import '../Styles/FighterImage.css'


interface FighterItems {
    name: string 
}


function FighterImage({name} : FighterItems) {
    const [failed, setFailed] = useState('');

    const src = failed === name ? '/NoFighter.png' : `/DownloadedImages/${name}.png`;

    return(

        <img className='FighterImage' 
        src={src}
        onError={() => setFailed(name)}></img>

    );
}

export default FighterImage;